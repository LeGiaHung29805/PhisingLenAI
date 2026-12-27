"""M1 acceptance. Use isolated disposable databases, never the configured API DB."""

from contextlib import contextmanager
import os
from pathlib import Path
import subprocess
from uuid import uuid4

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
import psycopg
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict, make_conninfo
import pytest
from sqlalchemy import select

from phisinglenai.api.context import create_context_app
from phisinglenai.persistence import Database
from phisinglenai.persistence.grants import grant_runtime
from phisinglenai.persistence.models import load_models
from tests.api.test_context import propose, scenario

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "docs/specs/002-hax-postgresql-handover/database"


@pytest.fixture
def cluster():
    dsn = os.getenv("CONTEXT_TEST_DSN")
    if not dsn:
        pytest.skip("M1 requires CONTEXT_TEST_DSN pointing to a disposable test cluster")
    return dsn


@contextmanager
def disposable_database(cluster, *, template=None):
    name = "m1_" + uuid4().hex
    with psycopg.connect(cluster, autocommit=True) as admin:
        statement = sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name))
        if template is not None:
            statement += sql.SQL(" TEMPLATE {}").format(sql.Identifier(template))
        admin.execute(statement)
        try:
            yield make_conninfo(cluster, dbname=name)
        finally:
            admin.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(name)))


def upgrade(dsn, revision="0002"):
    db = Database(dsn)
    try:
        with db.engine.begin() as connection:
            config = Config(str(ROOT / "alembic.ini"))
            config.attributes["connection"] = connection
            command.upgrade(config, revision)
    finally:
        db.close()


def assert_m1(db):
    for schema, expected in (("app", 31), ("research", 8)):
        count = db.execute(
            "SELECT count(*) FROM pg_tables WHERE schemaname=%s", (schema,)
        ).fetchone()[0]
        assert count == expected
    assert db.execute("SELECT version_num FROM public.alembic_version").fetchone() == ("0002",)
    assert db.execute("SELECT count(*) FROM app.model_bundle").fetchone() == (0,)
    assert db.execute("SELECT count(*) FROM app.deployment").fetchone() == (0,)
    assert db.execute("SELECT count(*) FROM research.scenario").fetchone() == (0,)
    assert db.execute(
        "SELECT count(*) FROM pg_trigger WHERE NOT tgisinternal AND tgenabled='O' "
        "AND tgname IN ('immutable_audit','immutable_assessment','immutable_context')"
    ).fetchone() == (3,)
    assert db.execute(
        "SELECT count(*) FROM pg_indexes WHERE schemaname='app' AND indexname IN "
        "('assessment_owner_time','trace_lookup','context_pending','context_expiry')"
    ).fetchone() == (4,)


def test_migrate_empty_and_run_handover_assertions(cluster, monkeypatch):
    with disposable_database(cluster) as dsn:
        monkeypatch.setenv("MIGRATION_DATABASE_URL", dsn)
        command.upgrade(Config(str(ROOT / "alembic.ini")), "0002")
        upgrade(dsn)  # Re-running an applied migration must do nothing.
        with psycopg.connect(dsn, autocommit=True) as db:
            assert_m1(db)
            for filename in ("002_seed.sql", "003_assertions.sql"):
                db.execute((FIXTURES / filename).read_text(encoding="utf8"))
            assert db.execute("SELECT count(*) FROM research.scenario").fetchone() == (26,)
            assert db.execute("SELECT count(*) FROM app.principal").fetchone() == (0,)


def test_upgrade_preserves_rows_and_maps_json(cluster):
    with disposable_database(cluster) as dsn:
        upgrade(dsn, "0001")
        key = uuid4()
        with psycopg.connect(dsn) as conn:
            assert conn.execute("SELECT to_regclass('app.context_trace')").fetchone() == (None,)
            conn.execute("INSERT INTO app.principal(id,subject) VALUES (%s,'example')", (key,))
        upgrade(dsn)
        db = Database(dsn, pool_size=1, pool_timeout=0.1)
        try:
            app = load_models(db.engine)
            assert len(app) == 31
            assert len(load_models(db.engine, research=True)) == 8
            with db.session() as session:
                assert session.get(app["principal"], key).subject == "example"
                session.add(app["trace_event"](
                    trace_id=key, stage="probe", reason_code="OK", data_redacted={"status": 200}
                ))
            with db.session() as session:
                assert session.scalar(select(app["trace_event"])).data_redacted == {"status": 200}
            with pytest.raises(RuntimeError, match="abort"):
                with db.connect() as connection:
                    connection.execute("DELETE FROM app.principal")
                    raise RuntimeError("abort")
            with db.connect() as connection:
                assert connection.execute("SELECT count(*) FROM app.principal").fetchone() == (1,)
                with pytest.raises(psycopg.OperationalError, match="unavailable"):
                    with db.connect():
                        pytest.fail("pool exceeded configured capacity")
            assert db.engine.pool.checkedout() == 0
        finally:
            db.close()


@pytest.fixture
def runtime(cluster):
    role = "m1_runtime_" + uuid4().hex
    with psycopg.connect(cluster, autocommit=True) as admin:
        admin.execute(sql.SQL("CREATE ROLE {} NOLOGIN").format(sql.Identifier(role)))
        try:
            with disposable_database(cluster) as dsn:
                upgrade(dsn)
                with psycopg.connect(dsn) as conn:
                    with pytest.raises(ValueError):
                        grant_runtime(conn, conn.info.user)
                    grant_runtime(conn, role)
                    grant_runtime(conn, role)
                pool = Database(dsn, pool_size=1)

                @contextmanager
                def connect():
                    with pool.connect() as conn:
                        conn.execute(sql.SQL("SET LOCAL ROLE {}").format(sql.Identifier(role)))
                        yield conn

                try:
                    yield pool, connect
                finally:
                    pool.close()
        finally:
            admin.execute(sql.SQL("DROP ROLE {}").format(sql.Identifier(role)))


@pytest.fixture
def database(runtime):
    # Reuse the disposable scenario seed from test_context only as the DB owner.
    return runtime[0].connect


def test_runtime_access_and_owner_boundaries(runtime, scenario):
    _, connect = runtime
    _, path, _, _, owner, _ = scenario
    with TestClient(create_context_app(connect, lambda token: owner),
                    headers={"Authorization": "Bearer test"}) as client:
        body = propose(client, path)
        assert client.post(path + "/confirm", json=body).json()["revision"] == 1
        assert client.get(path).json()["facts"][0]["code"] == "PENDING"
        with runtime[0].connect() as owner_conn:
            with pytest.raises(psycopg.errors.RaiseException), owner_conn.transaction():
                owner_conn.execute("UPDATE app.context_event SET code=code")
        assert client.request("DELETE", path, json={"revision": 1}).status_code == 200
    with connect() as conn:
        for protected in (
            "UPDATE app.principal SET id=id",
            "UPDATE app.role_grant SET principal_id=principal_id",
            "UPDATE app.assessment SET id=id",
            "UPDATE app.knowledge_release SET id=id",
            "UPDATE app.knowledge_item SET id=id",
            "UPDATE app.context_code SET release_id=release_id",
        ):
            with pytest.raises(psycopg.errors.RaiseException), conn.transaction():
                conn.execute(protected)
        for denied in (
            "SELECT * FROM research.scenario",
            "UPDATE app.principal SET state='DISABLED'",
            "UPDATE app.role_grant SET role='RELEASER'",
            "UPDATE app.assessment SET p1=0",
            "UPDATE app.knowledge_release SET state='PUBLISHED'",
            "DELETE FROM app.audit_event",
            "DELETE FROM app.llm_reservation",
            "CREATE TABLE app.unexpected(id int)",
        ):
            with pytest.raises(psycopg.errors.InsufficientPrivilege), conn.transaction():
                conn.execute(denied)
        conn.execute("INSERT INTO app.audit_event(action,resource,reason) VALUES ('A','B','C')")
        conn.execute(
            "INSERT INTO app.trace_event(trace_id,stage,reason_code) VALUES (%s,'a','b')",
            (uuid4(),),
        )


def pg_tool(dsn, tool, options, payload=None):
    # CI uses the service image so pg_dump always matches the PostgreSQL server.
    args = conninfo_to_dict(dsn)
    env = os.environ.copy()
    env["PGPASSWORD"] = args.get("password", "")
    if container := os.getenv("PG_TEST_CONTAINER"):
        cmd = ["docker", "exec", "-i", "-e", "PGPASSWORD", container, tool]
    else:
        cmd = [str(Path(os.environ["PG_TEST_BIN"]) / tool), "-h", args["host"], "-p", args["port"]]
    cmd.extend(["-U", args["user"], "-d", args["dbname"], *options])
    return subprocess.run(cmd, env=env, check=True, input=payload, stdout=subprocess.PIPE).stdout


def test_restore_to_fresh_database(cluster):
    tools = os.getenv("PG_TEST_BIN") or os.getenv("PG_TEST_CONTAINER")
    if os.getenv("GITHUB_ACTIONS") and not tools:
        pytest.fail("Set PG_TEST_CONTAINER to the disposable PostgreSQL service")
    with disposable_database(cluster) as origin:
        upgrade(origin)
        with psycopg.connect(origin) as conn:
            conn.execute("INSERT INTO app.principal(id,subject) VALUES (%s,'restore-check')", (uuid4(),))
        # Embedded local servers without matching client binaries can exercise
        # a physical clone. CI must restore a logical dump using the service image.
        template = None if tools else conninfo_to_dict(origin)["dbname"]
        with disposable_database(cluster, template=template) as restored:
            if tools:
                dump = pg_tool(origin, "pg_dump", ["--format=custom", "--no-acl"])
                pg_tool(restored, "pg_restore", ["--no-owner", "--exit-on-error"], dump)
            upgrade(restored)
            with psycopg.connect(restored) as conn:
                assert_m1(conn)
                assert conn.execute("SELECT subject FROM app.principal").fetchone() == ("restore-check",)
                with pytest.raises(psycopg.errors.ForeignKeyViolation), conn.transaction():
                    conn.execute("INSERT INTO app.role_grant VALUES (%s,'USER')", (uuid4(),))
                conn.execute("INSERT INTO app.audit_event(action,resource,reason) VALUES ('A','B','C')")
                with pytest.raises(psycopg.errors.RaiseException), conn.transaction():
                    conn.execute("DELETE FROM app.audit_event")
