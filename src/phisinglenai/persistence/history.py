"""Private history. Only the current owner can distinguish a tombstone from a miss."""
from base64 import b64decode, urlsafe_b64encode
from binascii import Error
from datetime import UTC, datetime
from uuid import UUID, uuid4

import psycopg
from psycopg.rows import dict_row
from sqlalchemy.exc import SQLAlchemyError

from phisinglenai.api.errors import Failure
from phisinglenai.verification.transaction import receipt, transaction


def missing(cur, owner, assessment=None, session=None):
    gone = cur.execute("""
        SELECT 1 FROM app.history_tombstone WHERE owner_id=%s
        AND (assessment_id=%s OR session_id=%s)
    """, (owner, assessment, session)).fetchone()
    raise Failure(410 if gone else 404)


def lock_turn(cur, owner, aid, trace):
    row = cur.execute("""
        SELECT trace_id,created_at<=clock_timestamp()-interval '30 days' AS elapsed
        FROM app.assessment WHERE id=%s AND owner_id=%s FOR UPDATE
    """, (aid, owner)).fetchone()
    if not row:
        missing(cur, owner, aid)
    trace.link_root(row["trace_id"])
    return row


def _cursor(time, aid):
    stamp = time.astimezone(UTC).isoformat(timespec="microseconds")
    return urlsafe_b64encode(stamp.encode("ascii") + aid.bytes).decode("ascii")


def _decode(token):
    try:
        data = b64decode(token, altchars=b"-_", validate=True)
        time = datetime.fromisoformat(data[:-16].decode("ascii"))
        aid = UUID(bytes=data[-16:])
        if time.tzinfo is None or _cursor(time, aid) != token:
            raise ValueError
        return time, aid
    except (ValueError, Error, OverflowError):
        raise Failure(422) from None


def page(database, actor, cursor, limit):
    with transaction(database, actor) as cur:
        position = _decode(cursor) if cursor is not None else ()
        where = "AND (a.created_at,a.id)<(%s,%s)" if position else ""
        rows = cur.execute("""
            SELECT a.id AS assessment_id,a.created_at,m.level,a.mode
            FROM app.assessment a JOIN app.assessment_manifest m ON m.assessment_id=a.id
            WHERE a.owner_id=%s AND a.created_at>statement_timestamp()-interval '30 days'
        """ + where + " ORDER BY a.created_at DESC,a.id DESC LIMIT %s",
                           (actor.id, *position, limit + 1)).fetchall()
    last = rows[limit - 1] if len(rows) > limit else None
    return dict(items=rows[:limit],
                next_cursor=_cursor(last["created_at"], last["assessment_id"]) if last else None)


def remove(database, actor, trace, aid, key, store):
    with transaction(database, actor) as cur:
        lock_turn(cur, actor.id, aid, trace)
        receipt(cur, trace, actor.id, "delete_assessment", key, {"id": str(aid)}, aid)
        snap = cur.execute("SELECT app.erase_one(%s,%s) AS id", (actor.id, aid)).fetchone()["id"]
    # Commit the deletion intent before touching the filesystem. The queue survives
    # an interrupted response, a failed unlink or a failed ACK.
    if snap and store:
        try:
            with database.engine.begin() as conn:
                with conn.connection.driver_connection.cursor(row_factory=dict_row) as cur:
                    purge_object(cur, store, snap)
        except (OSError, psycopg.Error, SQLAlchemyError, ValueError):
            # The worker retries from app.object_purge. Only the opaque ID is retained.
            return


def enqueue(database, actor, trace, key):
    with transaction(database, actor) as cur:
        # The receipt commits with the frozen set. Retries cannot extend the cutoff.
        job = uuid4()
        old = receipt(cur, trace, actor.id, "delete_history", key, {"confirm": "all"}, job, generated=True)
        if old:
            return {"deletion_job_id": old["resource_id"]}
        cur.execute("""
            WITH visible AS MATERIALIZED (
                SELECT id FROM app.assessment WHERE owner_id=%s AND created_at<=statement_timestamp()
            ), queued AS (
                INSERT INTO app.deletion_job(id,owner_id,state,pending_count,cutoff_at,finished_at)
                SELECT %s,%s,CASE WHEN count(*)=0 THEN 'COMPLETE' ELSE 'QUEUED' END,
                    count(*),statement_timestamp(),CASE WHEN count(*)=0 THEN statement_timestamp() END
                FROM visible RETURNING id
            )
            INSERT INTO app.deletion_target SELECT queued.id,visible.id FROM queued,visible
        """, (actor.id, job, actor.id))
        cur.execute("""
            INSERT INTO app.audit_event(actor_id,action,resource,reason)
            VALUES (%s,'DELETE_HISTORY',%s,'OWNER')
        """, (actor.id, str(job)))
    return {"deletion_job_id": job}


def progress(database, actor, job):
    with transaction(database, actor) as cur:
        row = cur.execute("""
            SELECT state,pending_count,finished_at FROM app.deletion_job WHERE owner_id=%s AND id=%s
        """, (actor.id, job)).fetchone()
        if not row:
            raise Failure(404)
        return row


def purge_object(cur, store, snap=None, *, failed=None):
    # Unlink before committing the claim. Failure rolls back and requeues.
    row = cur.execute("SELECT app.claim_purge(%s,%s::uuid[]) AS snapshot_id",
                      (snap, failed or [])).fetchone()
    if not row["snapshot_id"]:
        return False
    try:
        if store is None:
            raise OSError("Snapshot storage unavailable")
        store.delete(store.ref_for(row["snapshot_id"]))
    except (OSError, ValueError):
        if failed is not None:
            failed.append(row["snapshot_id"])
        raise
    return True


def sweep_history(db, store, limit=100):
    """Commit each step independently. A second worker can skip locked jobs."""
    if not 1 <= limit <= 1000:
        raise ValueError("Expected a bounded batch")
    stats = dict(history_steps=0, objects=0, object_errors=0)
    # Retry a failed unlink next sweep without blocking other objects in this batch.
    failed = []
    for _ in range(limit):
        with db.transaction(), db.cursor(row_factory=dict_row) as cur:
            cur.execute("SET LOCAL lock_timeout='1s'")
            changed = cur.execute("SELECT app.erase_next() AS changed").fetchone()["changed"]
            stats["history_steps"] += int(changed)
        try:
            with db.transaction(), db.cursor(row_factory=dict_row) as cur:
                purged = purge_object(cur, store, failed=failed)
                stats["objects"] += int(purged)
        except (OSError, ValueError):
            stats["object_errors"] += 1
            continue
        if not (changed or purged):
            break
    return stats
