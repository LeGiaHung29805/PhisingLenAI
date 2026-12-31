"""Isolated M2 database. Test the application with a real, restricted login."""
from dataclasses import dataclass, field
import os
from pathlib import Path
import secrets
from uuid import uuid4

from alembic import command
from alembic.config import Config
import psycopg
from psycopg import sql
from psycopg.conninfo import make_conninfo
import pytest

from phisinglenai.persistence import Database
from phisinglenai.persistence.grants import grant_runtime


@dataclass
class AccessDB:
    owner: Database
    runtime: Database
    runtime_dsn: str = field(repr=False)


@pytest.fixture(scope="module")
def access_db():
    cluster = os.getenv("CONTEXT_TEST_DSN")
    if not cluster:
        pytest.skip("M2 needs CONTEXT_TEST_DSN on a disposable cluster")
    name = "m2_" + uuid4().hex
    role = "runtime_" + uuid4().hex
    password = secrets.token_urlsafe(32)
    owner = Database(make_conninfo(cluster, dbname=name))
    dsn = make_conninfo(cluster, dbname=name, user=role, password=password)
    runtime = Database(dsn)
    with psycopg.connect(cluster, autocommit=True) as admin:
        admin.execute(sql.SQL("CREATE ROLE {} LOGIN PASSWORD {}").format(
            sql.Identifier(role), sql.Literal(password)))
        try:
            admin.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
            try:
                with owner.engine.begin() as conn:
                    config = Config(str(Path(__file__).resolve().parents[2] / "alembic.ini"))
                    config.attributes["connection"] = conn
                    command.upgrade(config, "head")
                with owner.connect() as conn:
                    grant_runtime(conn, role)
                    # Existing M3–M7 fixtures refer to this isolated synthetic source.
                    conn.execute("""INSERT INTO app.source VALUES
                        (gen_random_uuid(),'https://synthetic.example/item','fixture',repeat('c',64),now(),
                         now()+interval '2 days','APPROVED',0)""")
                yield AccessDB(owner, runtime, dsn)
            finally:
                runtime.close()
                owner.close()
                admin.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(name)))
        finally:
            admin.execute(sql.SQL("DROP ROLE {}").format(sql.Identifier(role)))


@pytest.fixture
def database(access_db):
    return access_db.owner.connect
