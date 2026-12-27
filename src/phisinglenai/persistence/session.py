"""One bounded SQLAlchemy pool per process, shared with the native P0 adapter."""

from collections.abc import Iterator
from contextlib import contextmanager
from math import isfinite

import psycopg
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.exc import DBAPIError, TimeoutError as PoolTimeout
from sqlalchemy.orm import Session, sessionmaker


def create_pool(
    dsn: str, *, pool_size: int = 5, pool_timeout: float = 2.0, connect_timeout: int = 3
) -> Engine:
    if not dsn.strip():
        raise ValueError("A PostgreSQL DSN is required")
    if pool_size < 1 or connect_timeout < 1 or pool_timeout <= 0 or not isfinite(pool_timeout):
        raise ValueError("Database pool size and timeouts must be positive and finite")

    # Keep credentials out of engine repr and don't interpolate percent escapes.
    target = dsn.replace("postgresql+psycopg://", "postgresql://", 1)
    return create_engine(
        "postgresql+psycopg://",
        creator=lambda: psycopg.connect(target, connect_timeout=connect_timeout),
        pool_size=pool_size,
        max_overflow=0,
        pool_timeout=pool_timeout,
        pool_pre_ping=True,
        hide_parameters=True,
    )


class Database:
    def __init__(
        self, dsn: str, *, pool_size: int = 5, pool_timeout: float = 2.0, connect_timeout: int = 3
    ) -> None:
        self.engine = create_pool(
            dsn, pool_size=pool_size, pool_timeout=pool_timeout, connect_timeout=connect_timeout
        )
        self._sessions = sessionmaker(self.engine, expire_on_commit=False)

    @contextmanager
    def session(self) -> Iterator[Session]:
        """Commit only on normal exit, rollback on exceptions, always release the lease."""
        with self._sessions.begin() as session:
            yield session

    @contextmanager
    def connect(self) -> Iterator[psycopg.Connection]:
        """Use P0's native transaction API without closing the pooled physical connection."""
        try:
            with self.engine.connect() as connection:
                db = connection.connection.driver_connection
                with db.transaction():
                    yield db
        except (PoolTimeout, DBAPIError) as exc:
            # Existing native callers handle psycopg.Error as service unavailable.
            raise psycopg.OperationalError("Database connection unavailable") from exc

    def close(self) -> None:
        self.engine.dispose()
