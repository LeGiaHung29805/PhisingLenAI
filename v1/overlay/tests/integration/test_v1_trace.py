"""Faults in a disposable database. Never replay a POST or an assessment marker."""

import json
import os
from pathlib import Path

import pytest

from phisinglenai.observability.service import Telemetry


def record(name, **fields):
    if path := os.getenv("M12_EVIDENCE_DIR"):
        (Path(path) / f"trace-fault-{name}.json").write_text(json.dumps(fields), encoding="ascii")


@pytest.mark.parametrize("fault", ["lock", "slow", "permanent", "persistent_lock"])
def test_terminal(access_db, fault, capsys, monkeypatch):
    engine = access_db.runtime.engine
    log = Telemetry(engine, "replay")
    trace = log.start("analyze")
    trace.persist_receipt()
    trace.access(True)
    handle = access_db.owner.engine.raw_connection()
    owner = handle.driver_connection
    states = []

    classify = log._cause

    def error(exc):
        states.append(classify(exc))
        if fault == "lock":
            owner.rollback()
        return states[-1]

    try:
        if fault in ("lock", "persistent_lock"):
            owner.execute("LOCK TABLE app.trace_event IN SHARE MODE")
        else:
            # A sequence survives transaction rollback. Delay only the first
            # terminal statement and let a subsequent delivery complete.
            owner.execute("CREATE SEQUENCE app.test_pause")
            body = (
                "IF nextval('app.test_pause')=1 THEN PERFORM pg_sleep(1.5); END IF;"
                if fault == "slow"
                else "RAISE EXCEPTION 'test-marker-private' USING ERRCODE='23514';"
            )
            owner.execute(
                """
                CREATE FUNCTION app.simulate_trace_write() RETURNS trigger
                LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
                BEGIN """
                + body
                + """ RETURN NEW; END $$;
                CREATE TRIGGER test_pause BEFORE INSERT ON app.trace_event FOR EACH ROW
                WHEN (NEW.stage='request_finished') EXECUTE FUNCTION app.simulate_trace_write()
            """
            )
            owner.commit()
        monkeypatch.setattr(log, "_cause", error)
        trace.finish(200)
        trace.finish(200)
    finally:
        owner.rollback()
        if fault not in ("lock", "persistent_lock"):
            owner.execute("""
                DROP TRIGGER IF EXISTS test_pause ON app.trace_event;
                DROP FUNCTION IF EXISTS app.simulate_trace_write();
                DROP SEQUENCE IF EXISTS app.test_pause
            """)
            owner.commit()
        handle.close()
    text = capsys.readouterr().out
    assert "test-marker-private" not in text and "INSERT INTO" not in text
    rows = [json.loads(s) for s in text.splitlines() if s.startswith("{")]
    with access_db.owner.connect() as db:
        saved = db.execute(
            """
            SELECT seq,stage FROM app.trace_event WHERE attempt_id=%s ORDER BY seq
        """,
            (trace.attempt_id,),
        ).fetchall()
        ingress = db.execute(
            "SELECT count(*) FROM app.ops_ingress WHERE attempt_id=%s", (trace.attempt_id,)
        ).fetchone()[0]
    failures = log.metrics.snapshot()["trace_failures"]
    record(
        fault,
        states=states,
        stages=[s for _, s in saved],
        ingress=ingress,
        losses=failures,
        recovered=sum(r.get("reason_code") == "TRACE_WRITE_RECOVERED" for r in rows),
    )
    assert ingress == 1 and sum(r.get("stage") == "request_finished" for r in rows) == 1
    if fault in ("lock", "slow"):
        assert states == (["55P03"] if fault == "lock" else ["57014"])
        assert saved == [(1, "request_received"), (2, "access_checked"), (3, "request_finished")]
        assert failures == 0
        assert rows[-1]["reason_code"] == "TRACE_WRITE_RECOVERED"
    else:
        assert states == (["23514"] if fault == "permanent" else ["55P03", "55P03"])
        assert saved == [(1, "request_received")] and failures == 1
        assert rows[-1]["reason_code"] == "TRACE_WRITE_FAILED"
    assert rows[-1]["db_state"] == states[-1]


@pytest.mark.parametrize("which", ["ingress", "receipt", "terminal"])
def test_committed_but_ack_missing(access_db, which, monkeypatch, capsys):
    """Drop an ACK after the independent transaction has really committed."""
    log = Telemetry(access_db.runtime.engine, "replay")
    trace = log.start("analyze")
    fn = "_insert_ingress" if which == "ingress" else "_insert_events"
    original = getattr(log, fn)
    lost = 0

    class LostAck(Exception):
        connection_invalidated = True

    def deliver(*args):
        nonlocal lost
        original(*args)
        if not lost and (
            which == "ingress" or (which == "receipt") == (args[0][-1]["stage"] == "request_received")
        ):
            lost += 1
            raise LostAck("private-marker")

    monkeypatch.setattr(log, fn, deliver)
    trace.persist_receipt()
    trace.access(True)
    trace.finish(200)
    trace.finish(200)
    assert lost == 1 and not log.metrics.snapshot()["trace_failures"]
    assert not log.metrics.snapshot()["ingress_failures"]
    assert "private-marker" not in capsys.readouterr().out
    with access_db.owner.connect() as db:
        assert (
            db.execute(
                "SELECT count(*) FROM app.ops_ingress WHERE attempt_id=%s", (trace.attempt_id,)
            ).fetchone()[0]
            == 1
        )
        stages = db.execute(
            "SELECT seq,stage FROM app.trace_event WHERE attempt_id=%s ORDER BY seq", (trace.attempt_id,)
        ).fetchall()
    assert stages == [(1, "request_received"), (2, "access_checked"), (3, "request_finished")]
    record("ack-" + which, committed=1, count=len(stages), ingress=1, losses=0)
