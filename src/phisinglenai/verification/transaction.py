"""Short, local-only commands. The receipt and the state change commit together."""
from contextlib import contextmanager
from hashlib import sha256

import psycopg
from psycopg.rows import dict_row

from phisinglenai.api.dependencies import check_active
from phisinglenai.api.errors import Failure
from phisinglenai.persistence.idempotency import fingerprint


@contextmanager
def transaction(database, actor):
    try:
        with database.engine.begin() as conn:
            conn.exec_driver_sql("SET LOCAL lock_timeout = '1s'")
            conn.exec_driver_sql("SET LOCAL statement_timeout = '3s'")
            check_active(conn, actor)
            with conn.connection.driver_connection.cursor(row_factory=dict_row) as cur:
                yield cur
    except psycopg.Error:
        raise Failure(503) from None


def receipt(cur, trace, owner, operation, key, payload, resource, *, proposal_id=None, generated=False):
    """Call after locking the target, before effects. Rollback also discards the new receipt."""
    if not key or not key.strip() or len(key) > 200 or "\0" in key:
        raise Failure(422)
    try:
        identity = (owner, operation, sha256(key.encode()).hexdigest())
        digest = fingerprint(payload)
    except UnicodeError:
        raise Failure(422) from None
    created = cur.execute("""
        INSERT INTO app.idempotency AS i
            (owner_id,operation,key,payload_hash,resource_id,proposal_id,status,expires_at)
        VALUES (%s,%s,%s,%s,%s,%s,'COMPLETE',clock_timestamp()+interval '24 hours')
        ON CONFLICT (owner_id,operation,key) DO UPDATE SET
            payload_hash=excluded.payload_hash,resource_id=excluded.resource_id,
            proposal_id=excluded.proposal_id,status='COMPLETE',expires_at=excluded.expires_at
        WHERE i.expires_at<=clock_timestamp() RETURNING 1
    """, (*identity, digest, resource, proposal_id)).fetchone()
    if created:
        trace.idempotency("CLAIMED")
        return None
    old = cur.execute("""
        SELECT payload_hash,resource_id,proposal_id,status FROM app.idempotency
        WHERE owner_id=%s AND operation=%s AND key=%s
    """, identity).fetchone()
    if old["payload_hash"] != digest:
        trace.idempotency("CONFLICT")
        raise Failure(409)
    if old["status"] == "DELETED":
        trace.idempotency("DELETED")
        raise Failure(410)
    if (not generated and old["resource_id"] != resource) or old["status"] != "COMPLETE":
        raise Failure(409)
    trace.idempotency("REPLAY")
    return old
