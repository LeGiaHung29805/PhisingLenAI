"""Real process loss, real PostgreSQL locks, disposable replay profile only."""

import json
import os
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path

import pytest

from tests.integration.conftest import access_db  # noqa: F401

CHILD = r"""
import asyncio, json, os, sys
from phisinglenai.api.middleware import RequestBoundary, BASE
from phisinglenai.observability.service import Telemetry
from phisinglenai.persistence import Database

config = json.loads(sys.stdin.readline())
db = Database(config["dsn"], pool_size=2)
t = Telemetry(db.engine, "replay")
if hasattr(t, "enable_spool"):
    t.enable_spool(config["path"], wire=True)
if config["mode"] == "recover":
    if hasattr(t, "drain_spool"):
        from time import monotonic, sleep
        deadline = monotonic() + 10
        t._spool.start()
        try:
            while monotonic() < deadline:
                with t._spool.db() as journal:
                    if journal.execute("SELECT count(*) FROM pending").fetchone()[0] == 0:
                        break
                sleep(0.05)
            else:
                sys.exit(75)
        finally:
            t._spool.close()
    db.close()
    sys.exit(0)

async def receive():
    return {"type": "http.request", "body": b"private-marker"}

async def send(message):
    if message["type"] == "http.response.body" and config["mode"] == "crash":
        os._exit(71)

async def handler(scope, receive, send):
    trace = scope["state"]["trace"]
    trace.access(True)
    await send({"type":"http.response.start", "status":200, "headers":[]})
    await send({"type":"http.response.body", "body":b"private-marker"})

asyncio.run(RequestBoundary(handler, telemetry=t, limit=1024)(
    {"type":"http","method":"POST","path":BASE+"/analyze","headers":[]},receive,send))
os._exit(72)
"""


@pytest.mark.parametrize("scenario", ["crash", "outage"])
def test_restart(access_db, tmp_path, scenario):  # noqa: F811
    path = tmp_path / "events.sqlite3"

    def child(mode, exit_code):
        data = {"dsn": access_db.runtime_dsn, "mode": mode, "path": str(path)}
        result = subprocess.run(
            [sys.executable, "-c", CHILD],
            check=False,
            input=json.dumps(data).encode(),
            capture_output=True,
            timeout=30,
        )
        if result.returncode != exit_code:
            pytest.fail("unexpected subprocess status " + str(result.returncode))
        assert b"private-marker" not in result.stdout + result.stderr

    with access_db.owner.connect() as conn:
        since = conn.execute("SELECT clock_timestamp()").fetchone()[0]
        if scenario == "outage":
            conn.execute("LOCK TABLE app.ops_ingress, app.trace_event IN SHARE MODE")
        child(scenario, 71 if scenario == "crash" else 72)
    for file in tmp_path.glob("events.sqlite3*"):
        assert b"private-marker" not in file.read_bytes()

    def count():
        if not path.exists():
            return 0
        with closing(sqlite3.connect(path)) as journal:
            return journal.execute("SELECT count(*) FROM pending").fetchone()[0]

    pending = count()
    child("recover", 0)
    assert count() == 0
    child("recover", 0)
    assert count() == 0
    with access_db.owner.connect() as conn:
        rows = conn.execute(
            """
          SELECT i.attempt_id,array_agg(t.stage ORDER BY t.seq)
          FROM app.ops_ingress i JOIN app.trace_event t USING(attempt_id)
          WHERE i.received_at >= %s GROUP BY i.attempt_id ORDER BY min(i.received_at)
        """,
            (since,),
        ).fetchall()
    result = [stages for _, stages in rows]
    folder = Path(os.environ["M12_EVIDENCE_DIR"])
    (folder / (scenario + ".json")).write_text(json.dumps(result), encoding="ascii")
    assert result and all(
        stages == ["request_received", "access_checked", "request_finished"]
        for stages in result
    )
    assert len(result) == 1
    assert pending == (3 if scenario == "outage" else 0)
    (folder / (scenario + "-pending.json")).write_text(
        json.dumps([pending, 0, 0]), encoding="ascii"
    )


def test_lease_and_full_queue(access_db, tmp_path, monkeypatch):  # noqa: F811
    """A crashed consumer cannot make a pending event vanish or pin it forever."""
    from phisinglenai.observability import durable
    from phisinglenai.observability.service import Telemetry

    engine = access_db.runtime.engine
    path = tmp_path / "events.sqlite3"
    log = Telemetry(engine, "replay")
    log.enable_spool(path)
    first, rejected = [log.start("analyze")._events[0] for _ in range(2)]
    log._spool.enqueue("events", [first])
    with log._spool.db() as db:
        db.execute("UPDATE pending SET lease='lost', due=?", (durable.time() + 30,))
    other = Telemetry(engine, "replay")
    other.enable_spool(path)
    assert other.drain_spool() == 0
    monkeypatch.setattr(durable, "LIMIT", 1)
    with pytest.raises(durable.Unavailable):
        other._spool.enqueue("events", [rejected])
    with log._spool.db() as db:
        assert db.execute("SELECT count(*) FROM pending").fetchone() == (1,)
    now = durable.time()
    monkeypatch.setattr(durable, "time", lambda: now + 31)
    assert other.drain_spool() == 1 and log.drain_spool() == 0
    with access_db.owner.connect() as db:
        rows = db.execute(
            "SELECT event_id FROM app.trace_event WHERE event_id IN (%s,%s)",
            (first["event_id"], rejected["event_id"]),
        ).fetchall()
    assert rows == [(first["event_id"],)]
    folder = Path(os.environ["M12_EVIDENCE_DIR"])
    (folder / "lease.json").write_text(
        json.dumps({"refused_overflow": True, "delivered": 1, "duplicates": 0}),
        encoding="ascii",
    )
