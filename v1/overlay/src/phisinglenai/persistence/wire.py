"""Synchronize write-only groups on the same psycopg transaction."""

from contextlib import contextmanager

import psycopg
from sqlalchemy.exc import DBAPIError


@contextmanager
def write_group(connection, enabled):
    if (
        not enabled
        or not connection.info.get("replay_batch")
        or not psycopg.Pipeline.is_supported()
    ):
        yield
        return
    raw = connection.connection.driver_connection
    try:
        with raw.pipeline():
            yield
    except psycopg.Error as error:
        # psycopg may surface a delayed server error when synchronizing,
        # outside the SQLAlchemy cursor call. Never include SQL or parameters.
        lost = raw.closed or raw.broken
        if lost:
            connection.invalidate(error)
        raise DBAPIError.instance(
            None,
            None,
            error,
            psycopg.Error,
            hide_parameters=True,
            connection_invalidated=lost,
        ) from error


@contextmanager
def trace_transaction(engine, enabled):
    """Queue BEGIN with the two trace writes. Driver syncs before committing.

    The transaction manager retains ownership through rollback. No statement
    depends on a pending result. Savepoints are handled on the ordinary path.
    """
    if not enabled or not psycopg.Pipeline.is_supported():
        with engine.begin() as conn:
            yield conn
        return
    with engine.connect() as conn:
        if not conn.info.get("replay_batch"):
            with conn.begin():
                yield conn
            return
        raw = conn.connection.driver_connection
        with write_group(conn, True), raw.transaction():
            yield conn


_INGRESS = """
INSERT INTO app.ops_ingress(attempt_id,env,operation,received_at)
VALUES (%s,%s,%s,%s) ON CONFLICT DO NOTHING
"""
_TIMERS = {
    ms: "SELECT set_config('lock_timeout','100ms',true),"
    f"set_config('statement_timeout','{ms}ms',true)"
    for ms in (300, 500)
}


def send_trace(engine, statement, events, *, receipt=False):
    """One flush for two independent receipt commits, or one terminal commit.

    Use a dedicated checkout only. Never enter this path for a decision, a
    business write or an existing transaction. On ambiguous commit the caller
    uses the same ingress ID and event IDs in the individual write protocol.
    """
    from pydantic_core import to_json

    if not psycopg.Pipeline.is_supported():
        return False
    db = engine.raw_connection()
    try:
        if not db.info.get("replay_batch"):
            return False
        raw = db.driver_connection
        if (
            raw.autocommit
            or raw.info.transaction_status != psycopg.pq.TransactionStatus.IDLE
        ):
            return False
        payload = to_json(events).decode()
        raw.autocommit = True
        try:
            with raw.cursor() as cur, raw.pipeline():
                if receipt:
                    event = events[0]
                    cur.execute("BEGIN")
                    cur.execute(_TIMERS[300])
                    cur.execute(
                        _INGRESS,
                        (
                            event["attempt_id"],
                            event["env"],
                            event["data_redacted"]["operation"],
                            event["occurred_at"],
                        ),
                    )
                    cur.execute("COMMIT")
                cur.execute("BEGIN")
                cur.execute(_TIMERS[500])
                cur.execute(statement, (payload,))
                cur.execute("COMMIT")
        finally:
            if not raw.closed:
                if raw.info.transaction_status != psycopg.pq.TransactionStatus.IDLE:
                    raw.rollback()
                raw.autocommit = False
        return True
    except Exception as exc:
        if db.driver_connection is not None and (
            db.driver_connection.closed or db.driver_connection.autocommit
        ):
            db.invalidate(exc)
        raise
    finally:
        db.close()

def deployment_reads(conn, control, locked, current):
    """Send three independent SELECTs in order. Never pipeline the commit.

    The caller already owns the business transaction. Under READ COMMITTED,
    PostgreSQL takes the last snapshot after both locking statements. No SQL
    contains user data. Returning None requests the ordinary SQLAlchemy path.
    """
    if (
        not conn.in_transaction()
        or not conn.info.get("replay_batch")
        or not psycopg.Pipeline.is_supported()
    ):
        return None
    raw = conn.connection.driver_connection
    if raw.autocommit or raw.info.transaction_status != psycopg.pq.TransactionStatus.INTRANS:
        return None
    with raw.cursor() as first, raw.cursor() as second, raw.cursor() as third:
        with write_group(conn, True):
            first.execute(control)
            second.execute(locked)
            third.execute(current)
        return second.fetchall(), third.fetchall()
