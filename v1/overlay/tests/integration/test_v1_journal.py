"""Restart, concurrency, unavailable storage and privacy at the journal boundary."""

import asyncio
import json
from concurrent.futures import ThreadPoolExecutor
from uuid import UUID, uuid4

import pytest

from phisinglenai.api.middleware import BASE, RequestBoundary
from phisinglenai.observability.service import Telemetry
from tests.integration.test_orchestrator import case, identity  # noqa: F401


def prepare(access_db, tmp_path):
    log = Telemetry(access_db.runtime.engine, "replay")
    log.enable_spool(tmp_path / "durable.sqlite3")
    return log


def rejected(*args):
    raise ConnectionError("do-not-store-this-error")


def rows(log):
    with log._spool.db() as db:
        return db.execute(
            "SELECT kind,tries,blocked FROM pending ORDER BY created"
        ).fetchall()


def test_restart_two_consumers_lost_ack(access_db, tmp_path, monkeypatch, capsys):
    log = prepare(access_db, tmp_path)
    request = log.start("analyze")
    request.persist_receipt()
    request.access(True)
    insert = log._insert_events

    def lost_ack(events, decision):
        insert(events, decision)
        rejected()

    with monkeypatch.context() as m:
        m.setattr(log, "_insert_events", lost_ack)
        request.finish(200)
        assert rows(log) == [("events", 0, 0)]
        assert log.drain_spool() == 0
        assert rows(log) == [("events", 1, 0)]
        assert log.drain_spool() == 0
    with log._spool.db() as db:
        db.execute("UPDATE pending SET due=0")
    other = prepare(access_db, tmp_path)
    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(lambda t: t.drain_spool(), (log, other)))
    assert sum(results) == 1
    assert not rows(other)
    assert "do-not-store-this-error" not in capsys.readouterr().out
    with access_db.owner.connect() as db:
        stages = db.execute(
            "SELECT stage FROM app.trace_event WHERE attempt_id=%s ORDER BY seq",
            (request.attempt_id,),
        ).fetchall()
    assert stages == [("request_received",), ("access_checked",), ("request_finished",)]


def test_tamper_and_retention(access_db, tmp_path):
    log = prepare(access_db, tmp_path)
    event = log.start("analyze")._events[0]
    queue = log._spool
    with pytest.raises(ValueError):
        queue.enqueue("events", [{**event, "html": "private-marker"}])
    with pytest.raises(ValueError):
        queue.enqueue("events", [{**event, "stage": "assessment_committed"}])
    with pytest.raises(ValueError):
        queue.enqueue("events", [{**event, "env": "production"}])
    queue.enqueue("events", [event])
    queue.enqueue("events", [event])
    assert len(rows(log)) == 1
    with queue.db() as db:
        body = json.loads(db.execute("SELECT body FROM pending").fetchone()[0])
        body[0][0]["data_redacted"]["raw"] = "bad"
        db.execute("UPDATE pending SET body=?", (json.dumps(body),))
    assert log.drain_spool() == 0
    assert rows(log) == [("events", 1, 1)]
    queue.enqueue("events", [log.start("ready")._events[0]])
    assert log.drain_spool() == 1
    assert len(rows(log)) == 1
    with queue.db() as db:
        db.execute("UPDATE pending SET created=0")
    assert not log.drain_spool() and not rows(log)
    assert log.metrics.snapshot()["trace_failures"] == 1


def test_no_success_when_both_stores_fail(access_db, tmp_path, monkeypatch):
    log = prepare(access_db, tmp_path)
    statuses = []

    async def app(scope, receive, send):
        monkeypatch.setattr(log, "_insert_events", rejected)
        monkeypatch.setattr(log._spool, "enqueue", rejected)
        await send({"type": "http.response.start", "status": 200, "headers": []})
        pytest.fail("a success must not escape")

    async def receive():
        return {"type": "http.request", "body": b"{}"}

    async def send(message):
        if message["type"] == "http.response.start":
            statuses.append(message["status"])

    middleware = RequestBoundary(app, telemetry=log, limit=500)
    scope = {"type": "http", "method": "POST", "path": BASE + "/analyze", "headers": []}
    asyncio.run(middleware(scope, receive, send))
    assert statuses == [503]
    assert log.metrics.snapshot()["trace_failures"] == 1


def test_ingress_and_receipt_survive_during_db_outage(access_db, tmp_path, monkeypatch):
    log = prepare(access_db, tmp_path)
    request = log.start("analyze")
    with monkeypatch.context() as m:
        m.setattr(log, "_insert_ingress", rejected)
        m.setattr(log, "_insert_events", rejected)
        request.persist_receipt()
        assert rows(log) == [("ingress", 0, 0), ("events", 0, 0)]
    assert prepare(access_db, tmp_path).drain_spool() == 2
    assert not rows(log)
    with access_db.owner.connect() as db:
        stages = db.execute(
            """SELECT stage FROM app.ops_ingress JOIN app.trace_event USING(attempt_id)
               WHERE attempt_id=%s""",
            (request.attempt_id,),
        ).fetchall()
    assert stages == [("request_received",)]


def test_no_payload_in_decision(access_db, tmp_path):
    log = prepare(access_db, tmp_path)
    trace = log.start("verify_answer")
    trace.link_root(uuid4())
    trace.decision(
        session_id=uuid4(),
        revision=1,
        epoch=2,
        turn_count=1,
        question="Q1",
        state="COMPLETED",
        mode="TEMPLATE",
        citations=["E01"],
    )
    trace.finish(200, persist=False)
    log._spool.enqueue("events", trace._events, trace._decision)
    with pytest.raises(ValueError):
        log._spool.enqueue(
            "events", trace._events, dict(trace._decision, citations=["private text"])
        )
    assert log.drain_spool() == 1
    assert not rows(log)

def test_post_commit_grant_checked_and_replay(case):  # noqa: F811
    from phisinglenai.api.dependencies import Principal
    from phisinglenai.api.errors import Failure
    from phisinglenai.assessment.service import read_assessment
    from tests.integration.test_orchestrator import ANALYZE, READ, request

    body = request()
    actor = Principal(case.owner, "USER")
    log = Telemetry(case.db.runtime.engine, "replay")
    with case.client() as client:
        initial = client.post(ANALYZE, json=body)
        assert initial.status_code == 200
        aid = UUID(initial.json()["assessment_id"])
        with case.db.runtime.engine.begin() as conn:
            fresh = read_assessment(conn, actor, aid, fresh_trace=log.start("analyze"))
            assert fresh == initial.json()
        with case.db.owner.connect() as db:
            db.execute("UPDATE app.principal SET state='DISABLED' WHERE id=%s", (case.owner,))
        with pytest.raises(Failure) as denied, case.db.runtime.engine.begin() as conn:
            read_assessment(conn, actor, aid, fresh_trace=log.start("analyze"))
        assert denied.value.status == 403
        with case.db.owner.connect() as db:
            db.execute("UPDATE app.principal SET state='ACTIVE' WHERE id=%s", (case.owner,))
        replay = client.post(ANALYZE, json=body)
        assert replay.status_code == 200
        assert replay.json() == client.get(READ + str(aid)).json()
        assert client.get(READ + str(aid), headers=case.other).status_code == 404
    assert len(case.stub.calls) == 1

def test_b1_pinned_reads_and_expiry(case):  # noqa: F811
    from dataclasses import replace
    from datetime import UTC, datetime, timedelta

    from phisinglenai.api.errors import Failure
    from phisinglenai.assessment.service import _confirm_pinned, select_deployment

    with case.db.runtime.engine.begin() as conn:
        original = conn.info.get("replay_batch")
        current = select_deployment(conn, "B1")
        assert current is not None
        now = datetime.now(UTC)
        valid = now + timedelta(minutes=5)
        try:
            conn.info["replay_batch"] = False
            assert not _confirm_pinned(conn, current, valid)
            conn.info["replay_batch"] = True
            assert _confirm_pinned(conn, current, valid)
            for pin, expiry in (
                (current, now - timedelta(seconds=1)),
                (replace(current, kb_revision=current.kb_revision + 1), valid),
                (replace(current, model_revision=current.model_revision + 1), valid),
            ):
                with pytest.raises(Failure) as error:
                    _confirm_pinned(conn, pin, expiry)
                assert error.value.status == 503
            assert select_deployment(conn, "B1", lock=True) == current
        finally:
            if original is None:
                conn.info.pop("replay_batch", None)
            else:
                conn.info["replay_batch"] = original


@pytest.mark.parametrize("changed", ["expired", "kb_revision", "model_revision"])
def test_batched_pin_failure_rolls_back(case, changed):  # noqa: F811
    from dataclasses import replace
    from datetime import UTC, datetime, timedelta

    from phisinglenai.persistence.wire import assessment_writes
    from sqlalchemy import text

    from phisinglenai.api.errors import Failure
    from phisinglenai.assessment.service import (
        _confirm_pinned,
        _pin_sql,
        select_deployment,
    )

    with case.db.runtime.engine.connect() as conn:
        original = conn.info.get("replay_batch")
        conn.info["replay_batch"] = True
        try:
            with pytest.raises(Failure) as exc, conn.begin():
                pin = select_deployment(conn, "B1")
                assert pin is not None
                expires = datetime.now(UTC) + timedelta(minutes=2)
                with assessment_writes(conn, True, _pin_sql()) as queued:
                    assert not queued
                    conn.execute(text("SELECT set_config('pla.test_pin', 'dirty', false)"))
                assert len(queued) == 1
                assert conn.scalar(text("SELECT current_setting('pla.test_pin')")) == "dirty"
                assert _confirm_pinned(conn, pin, expires, queued)
                if changed == "expired":
                    expires = datetime.now(UTC) - timedelta(seconds=1)
                else:
                    pin = replace(pin, **{changed: getattr(pin, changed) + 1})
                _confirm_pinned(conn, pin, expires, queued)
            assert exc.value.status == 503
            assert not conn.scalar(text("SELECT current_setting('pla.test_pin', true)"))
        finally:
            if original is None:
                conn.info.pop("replay_batch", None)
            else:
                conn.info["replay_batch"] = original


def test_first_read_does_not_share_parameters_or_commit(case):  # noqa: F811
    from phisinglenai.persistence.wire import first_read
    from sqlalchemy import text
    from sqlalchemy.exc import MultipleResultsFound, NoResultFound

    with case.db.runtime.engine.connect() as conn:
        original = conn.info.get("replay_batch")
        stmt = text("SELECT CAST(:owner AS uuid) AS owner FOR SHARE")
        try:
            for enabled in (True, False):
                conn.info["replay_batch"] = enabled
                for owner in (case.owner, uuid4()):
                    with conn.begin():
                        row = first_read(conn, stmt, {"owner": owner}, enabled=True, named=True)
                        assert row.owner == owner
                        assert conn.in_transaction()
                with conn.begin():
                    assert first_read(conn, text("SELECT 1 WHERE false"), {}, enabled=True, named=True) is None
                with pytest.raises(NoResultFound), conn.begin():
                    first_read(conn, text("SELECT 1 WHERE false"), {}, enabled=True)
                with pytest.raises(MultipleResultsFound), conn.begin():
                    first_read(conn, text("SELECT generate_series(1, 2)"), {}, enabled=True)
        finally:
            if original is None:
                conn.info.pop("replay_batch", None)
            else:
                conn.info["replay_batch"] = original
