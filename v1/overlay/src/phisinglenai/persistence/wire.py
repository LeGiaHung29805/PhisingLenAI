"""Synchronize write-only groups on the same psycopg transaction."""

from contextlib import contextmanager
from functools import lru_cache

import psycopg
from sqlalchemy.exc import DBAPIError, MultipleResultsFound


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


@contextmanager
def assessment_writes(conn, enabled, checks):
    """Queue ordered pin checks after the immutable writes, never the commit.

    Return their results only after a successful sync. READ COMMITTED gives
    the last statement a fresh snapshot after both preceding lock waits.
    """
    rows = []
    if (
        enabled
        and checks
        and conn.in_transaction()
        and conn.info.get("replay_batch")
        and psycopg.Pipeline.is_supported()
    ):
        raw = conn.connection.driver_connection
        if (
            not raw.autocommit
            and raw.info.transaction_status == psycopg.pq.TransactionStatus.INTRANS
        ):
            with raw.cursor() as first, raw.cursor() as second, raw.cursor() as third:
                with write_group(conn, True):
                    yield rows
                    first.execute(checks[0])
                    second.execute(checks[1])
                    third.execute(checks[2])
                rows.append((second.fetchall(), third.fetchall()))
            return
    with write_group(conn, enabled):
        yield rows


def deployment_reads(conn, control, locked, current):
    with assessment_writes(conn, True, (control, locked, current)) as rows:
        pass
    return rows[0] if rows else None


@lru_cache(maxsize=4)
def _query(statement, dialect):
    # The two constant TextClauses have only scalar named binds. Never cache
    # parameter values, identities, permissions, or results.
    return str(statement.compile(dialect=dialect))


def first_read(conn, statement, params, *, enabled, named=False):
    """Send implicit BEGIN and the first SELECT together on replay only.

    SQLAlchemy owns the transaction and its eventual COMMIT/ROLLBACK.
    For the claim guard we require exactly one row, for readback at most one.
    """
    if (
        enabled
        and conn.in_transaction()
        and not conn.in_nested_transaction()
        and conn.info.get("replay_batch")
        and psycopg.Pipeline.is_supported()
    ):
        raw = conn.connection.driver_connection
        if (
            not raw.autocommit
            and raw.info.transaction_status == psycopg.pq.TransactionStatus.IDLE
        ):
            factory = psycopg.rows.namedtuple_row if named else psycopg.rows.tuple_row
            with raw.cursor(row_factory=factory) as cursor:
                with write_group(conn, True):
                    cursor.execute(_query(statement, conn.dialect), params)
                rows = cursor.fetchmany(2)
                if len(rows) > 1:
                    raise MultipleResultsFound()
                if rows:
                    return rows[0]
                if named:
                    return None
                from sqlalchemy.exc import NoResultFound

                raise NoResultFound()
    result = conn.execute(statement, params)
    return result.one_or_none() if named else result.one()
