"""Only the deployment job supplies migration credentials, never the API."""

import os

from alembic import context
from sqlalchemy.engine import Connection

from phisinglenai.persistence import create_pool


def migrate(connection: Connection) -> None:
    context.configure(connection=connection, version_table_schema="public")
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    raise RuntimeError("Run against a dedicated PostgreSQL database without --sql")
elif (connection := context.config.attributes.get("connection")) is not None:
    migrate(connection)
else:
    url = os.environ.get("MIGRATION_DATABASE_URL")
    if not url:
        raise RuntimeError("Set MIGRATION_DATABASE_URL for the migration owner")
    engine = create_pool(url, pool_size=1)
    try:
        with engine.connect() as connection:
            migrate(connection)
    finally:
        engine.dispose()
