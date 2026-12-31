"""Check a restricted collector and its independent heartbeat probe."""

import json
from types import SimpleNamespace
from uuid import uuid4

from phisinglenai.observability import worker
from phisinglenai.persistence.grants import grant_observer
from tests.integration.test_orchestrator import case, identity


def test_heartbeat_with_restricted_role(case):
    with case.db.owner.engine.connect() as conn:
        role = "observer_" + uuid4().hex
        conn.exec_driver_sql("CREATE ROLE " + role)
        grant_observer(conn.connection.driver_connection, role)
        conn.exec_driver_sql("SET LOCAL ROLE " + role)
        assert worker.heartbeat(conn, "test") == "STALE"
        worker.collect(conn, "test")
        assert worker.heartbeat(conn, "test") == "OK"
        conn.exec_driver_sql("UPDATE app.ops_heartbeat SET partial=true WHERE env='test'")
        assert worker.heartbeat(conn, "test") == "PARTIAL"
        conn.exec_driver_sql(
            "UPDATE app.ops_heartbeat SET completed_at=now()-interval '301 seconds' WHERE env='test'"
        )
        assert worker.heartbeat(conn, "test") == "STALE"
        conn.rollback()


def test_recover_next_transaction_without_logging_secrets(case, monkeypatch, capsys):
    calls = []
    sleeps = []
    real = worker.collect

    def unreliable(conn, *args, **kwargs):
        calls.append(conn)
        if len(calls) == 1:
            raise RuntimeError("private-sentinel")
        return real(conn, *args, **kwargs)

    monkeypatch.setattr(worker, "collect", unreliable)
    monkeypatch.setattr(
        worker, "time", SimpleNamespace(monotonic=iter([1, 3, 61, 64]).__next__, sleep=sleeps.append)
    )
    capsys.readouterr()
    assert worker.run_cycles(case.db.owner, "test", cycles=2, interval=60, model=None, budget=None) == 1
    out = capsys.readouterr().out
    assert "private-sentinel" not in out
    reports = [json.loads(line) for line in out.splitlines()]
    assert [r["status"] for r in reports] == ["FAILED", "OK"]
    assert len(calls) == 2 and calls[0] is not calls[1] and sleeps == [58]


def test_check_exit_status_and_heartbeat_is_not_rewritten(case, monkeypatch, capsys):
    import sys

    # Reuse the disposable DB settings via the test fixture. Exercise CLI read-only
    # mode separately from the restricted-role integration above.
    with case.db.owner.connect() as db:
        db.execute(
            "UPDATE app.ops_heartbeat SET completed_at=now()-interval '301 seconds' WHERE env='test'"
        )
        before = db.execute("SELECT completed_at FROM app.ops_heartbeat WHERE env='test'").fetchone()
    monkeypatch.setenv("OBSERVER_DATABASE_URL", "test-fixture")
    monkeypatch.setattr(worker, "Database", lambda *args, **kwargs: case.db.owner)
    monkeypatch.setattr(sys, "argv", ["worker", "--env", "test", "--check"])
    capsys.readouterr()
    assert worker.main() == 1
    assert json.loads(capsys.readouterr().out)["heartbeat"] == "STALE"
    with case.db.owner.connect() as db:
        assert (
            db.execute("SELECT completed_at FROM app.ops_heartbeat WHERE env='test'").fetchone()
            == before
        )
    monkeypatch.setattr(sys, "argv", ["worker", "--env", "test"])
    assert worker.main() == 0
    capsys.readouterr()
    monkeypatch.setattr(sys, "argv", ["worker", "--env", "test", "--check"])
    assert worker.main() == 0
    assert json.loads(capsys.readouterr().out)["heartbeat"] == "OK"
