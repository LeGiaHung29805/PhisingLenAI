"""Synchronize write-only groups on the same psycopg transaction."""

from contextlib import contextmanager

import psycopg
from sqlalchemy.exc import DBAPIError


@contextmanager
def write_group(connection, enabled):
    if not enabled or not connection.info.get("replay_batch") or not psycopg.Pipeline.is_supported():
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
            None, None, error, psycopg.Error, hide_parameters=True, connection_invalidated=lost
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
