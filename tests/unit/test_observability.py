"""Request trace contract tests. PostgreSQL uses a new database on a disposable cluster."""
import asyncio
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import runpy
from uuid import UUID, uuid4

from alembic.migration import MigrationContext
from alembic.operations import Operations
import httpx
import psycopg
from psycopg import sql
import pytest
from sqlalchemy import create_engine, text

from phisinglenai.observability import service
from phisinglenai.observability.service import Telemetry


def records(capsys):
    return [json.loads(line) for line in capsys.readouterr().out.splitlines()]


def test_server_ids_correlation_and_one_terminal(capsys):
    telemetry = Telemetry()
    trace = telemetry.start("verify_answer")
    trace.access(True)
    root = uuid4()
    trace.link_root(root)
    trace.idempotency("REPLAY")
    with ThreadPoolExecutor(max_workers=4) as executor:
        list(executor.map(trace.finish, [200] * 8))
    events = records(capsys)
    assert [e["stage"] for e in events] == [
        "request_received", "access_checked", "idempotency_checked", "request_finished"
    ]
    assert [e["seq"] for e in events] == [1, 2, 3, 4]
    assert {UUID(e["trace_id"]) for e in events} == {trace.trace_id}
    assert {UUID(e["attempt_id"]) for e in events} == {trace.attempt_id}
    assert root != trace.trace_id != trace.attempt_id
    assert len({UUID(e["event_id"]) for e in events}) == 4
    assert [e["root_trace_id"] for e in events] == [None, None, str(root), str(root)]
    assert events[0]["parent_span_id"] is None
    assert events[-1]["span_id"] == events[0]["span_id"]
    for event in events[1:3]:
        assert event["parent_span_id"] == events[0]["span_id"]
        assert len(event["span_id"]) == 16 and int(event["span_id"], 16) > 0
    assert events[-1]["duration_ms"] >= 0
    assert telemetry.metrics.snapshot()["requests"][0]["count"] == 1


@pytest.mark.parametrize("code, reason", [
    (401, "UNAUTHORIZED"), (403, "FORBIDDEN"), (404, "NOT_FOUND"),
    (409, "REQUEST_IN_PROGRESS"), (413, "TOO_LARGE"), (422, "INVALID_REQUEST"),
    (429, "RATE_LIMITED"), (503, "NOT_READY"), (500, "INTERNAL_ERROR"),
])
def test_redacted_before_assessment(capsys, code, reason):
    telemetry = Telemetry()
    private = "https://secret.example/?token=FAKE Bearer TEST\nCookie: bad"
    trace = telemetry.start(private)
    with pytest.raises(ValueError):
        trace.idempotency(private)
    with pytest.raises(TypeError):
        trace.access(False, token=private)
    trace.access(False)
    trace.finish(code, reason_code=reason if code in (409, 503) else private)
    output = capsys.readouterr().out
    assert not any(s in output for s in ("secret", "FAKE", "Bearer", "Cookie", "token"))
    events = [json.loads(line) for line in output.splitlines()]
    assert all(event["root_trace_id"] is None for event in events)
    assert events[-1]["reason_code"] == reason
    assert events[-1]["data_redacted"] == {"operation": "unknown", "http_status": code}
    assert events[-1]["status"] == ("DENIED" if code < 500 else "ERROR")


def test_bounded_metrics_and_no_shared_mutation(monkeypatch):
    telemetry = Telemetry()
    ticks = iter([0, 150_000_000, 0, 151_000_000])
    monkeypatch.setattr(service, "monotonic_ns", lambda: next(ticks))
    for i in range(2):
        telemetry.start(f"unknown-{i}").finish(200)
    rows = telemetry.metrics.snapshot()["requests"]
    assert len(rows) == 1
    assert rows[0]["operation"] == "unknown" and rows[0]["status_class"] == "2xx"
    assert rows[0]["count"] == 2 and rows[0]["sum_ms"] == 301
    buckets = rows[0]["buckets"]
    assert buckets["150"] == 1 and buckets["500"] == buckets["+Inf"] == 2
    buckets["150"] = 100
    assert telemetry.metrics.snapshot()["requests"][0]["buckets"]["150"] == 1


def test_sink_failure_is_safe_even_inside_error_handler(capsys):
    class Unavailable:
        def begin(self):
            raise ConnectionError("postgresql://dsn-secret")

    telemetry = Telemetry(Unavailable())
    telemetry.start("health").finish(200, persist=False)
    assert telemetry.metrics.snapshot()["trace_failures"] == 0
    try:
        raise ValueError("raw-secret")
    except ValueError:
        trace = telemetry.start("ready")
        trace.finish(503)
    output = capsys.readouterr()
    assert "secret" not in output.out + output.err
    events = [json.loads(line) for line in output.out.splitlines()]
    assert events[-2]["stage"] == "request_finished"
    assert events[-1]["reason_code"] == "TRACE_WRITE_FAILED"
    assert events[-1]["trace_id"] == str(trace.trace_id)
    assert telemetry.metrics.snapshot()["trace_failures"] == 1


@pytest.fixture
def engine():
    dsn = os.getenv("CONTEXT_TEST_DSN")
    if not dsn:
        pytest.skip("set CONTEXT_TEST_DSN to an isolated PostgreSQL cluster")
    name = "trace_test_" + uuid4().hex
    root = Path(__file__).resolve().parents[2]
    base = root / "docs/specs/002-hax-postgresql-handover/database/001_schema.sql"
    migration = runpy.run_path(str(root / "migrations/versions/0003_access_tracing.py"))
    with psycopg.connect(dsn, autocommit=True) as admin:
        admin.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
        db = create_engine("postgresql+psycopg://", hide_parameters=True,
                           creator=lambda: psycopg.connect(dsn, dbname=name, connect_timeout=3))
        try:
            with psycopg.connect(dsn, dbname=name) as connection:
                connection.execute(base.read_text(encoding="utf8"))
            with db.begin() as connection:
                with Operations.context(MigrationContext.configure(connection)):
                    migration["upgrade"]()
            yield db
        finally:
            db.dispose()
            admin.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(name)))


def test_trace_survives_independent_rollback_and_filters_storage(engine):
    telemetry = Telemetry(engine, env="test")
    with engine.connect() as connection:
        connection.execute(text("INSERT INTO app.principal(id,subject) VALUES (:id,'test')"),
                           {"id": uuid4()})
        trace = telemetry.start("analyze")
        trace.access(True)
        trace.idempotency("CLAIMED")
        trace.finish(503)
        connection.rollback()
        assert connection.scalar(text("SELECT count(*) FROM app.principal")) == 0
    assert telemetry.metrics.snapshot()["trace_failures"] == 0
    rows = telemetry.lookup(trace.trace_id)
    assert [e["seq"] for e in rows] == [1, 2, 3, 4]
    assert rows[-1]["reason_code"] == "UNAVAILABLE"
    assert rows[-1]["ingested_at"].endswith("Z")
    assert Telemetry(engine, env="demo").lookup(trace.trace_id) == []
    assert telemetry.lookup(uuid4()) == []
    with engine.begin() as connection:
        connection.execute(text("""
            UPDATE app.trace_event SET data_redacted = jsonb_build_object('token', 'FAKE')
            WHERE trace_id = :trace_id
        """), {"trace_id": trace.trace_id})
    with pytest.raises(ValueError, match="Invalid trace fields"):
        telemetry.lookup(trace.trace_id)


@pytest.mark.parametrize("nested", [True, False])
def test_p0_correlates_with_host_and_ignores_untrusted_header(nested, caplog):
    from phisinglenai.api.context import create_context_app

    outer_id, spoofed_id = uuid4(), uuid4()
    inner = create_context_app(lambda: pytest.fail("unexpected DB"), lambda token: None)

    async def host(scope, receive, send):
        if nested:
            scope.setdefault("state", {})["trace_id"] = outer_id
        await inner(scope, receive, send)

    async def get_context():
        transport = httpx.ASGITransport(app=host)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            return await client.get(
                f"/assessments/{uuid4()}/sessions/{uuid4()}/context",
                headers={"X-Trace-Id": str(spoofed_id)},
            )

    with caplog.at_level("INFO", logger="context.audit"):
        response = asyncio.run(get_context())
    assert response.status_code == 401
    trace_id = UUID(response.headers["X-Trace-Id"])
    assert trace_id != spoofed_id
    assert (trace_id == outer_id) == nested
    assert [r.trace_id for r in caplog.records if r.name == "context.audit"] == [str(trace_id)]


def test_assessment_stage_and_batch_fields_are_closed(capsys):
    telemetry = Telemetry()
    parent = telemetry.start("analyze_batch")
    for index in (-1, True, 100, "secret"):
        with pytest.raises(ValueError):
            telemetry.start_item(parent.trace_id, index)
    trace = telemetry.start_item(parent.trace_id, 99)
    with pytest.raises(ValueError):
        trace.stage("secret")
    trace.stage("snapshot_checked")
    trace.stage("inference_finished", 503)
    trace.finish(503)
    parent.finish(200)
    events = records(capsys)
    assert len(events) == 6
    assert events[1]["data_redacted"] == {
        "operation": "analyze_item", "batch_trace_id": str(parent.trace_id), "item_index": 99,
    }
    assert events[2]["status"] == "OK"
    assert events[3]["status"] == "ERROR" and events[3]["reason_code"] == "UNAVAILABLE"
    assert "secret" not in str(events)


@pytest.mark.parametrize("commit", [True, False])
def test_marker_follows_business_transaction_only(engine, capsys, commit):
    telemetry = Telemetry(engine)
    trace = telemetry.start("analyze")
    assessment = uuid4()
    with engine.begin() as conn:
        trace.committed(conn, assessment)
        assert conn.scalar(text("SELECT assessment_id FROM app.trace_event")) == assessment
        if not commit:
            conn.rollback()
    if commit:
        trace.link_root(trace.trace_id)
    trace.finish(200 if commit else 503)
    rows = telemetry.lookup(trace.trace_id)
    assert [row["seq"] for row in rows] == ([1, 2, 3] if commit else [1, 3])
    assert rows[-1]["stage"] == "request_finished"
    if commit:
        assert rows[1]["stage"] == "assessment_committed"
        assert rows[1]["root_trace_id"] == str(trace.trace_id)
    else:
        assert all(row["root_trace_id"] is None for row in rows)
    logs = records(capsys)
    assert all(row["stage"] != "assessment_committed" for row in logs)
    assert str(assessment) not in str(logs)
    assert telemetry.metrics.snapshot()["trace_failures"] == 0


def test_evidence_trace_restricts_values_and_exposes_duration(capsys):
    trace = Telemetry().start("analyze")
    for duration, code in [(-1, "OK"), (True, "OK"), (1, "secret"), (1.2, "XAI_TIMEOUT")]:
        with pytest.raises(ValueError):
            trace.evidence(duration, code)
    trace.evidence(9, "XAI_TIMEOUT")
    trace.finish(200)
    start, stage, end = records(capsys)
    assert stage["data_redacted"] == {"operation": "analyze"}
    assert stage["status"] == "ERROR" and stage["reason_code"] == "XAI_TIMEOUT"
    assert stage["duration_ms"] == 9 and end["status"] == "OK"
    assert "secret" not in str(stage)
