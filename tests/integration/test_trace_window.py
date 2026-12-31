"""A-03 at the real page cap. A serial diagnostic sample, not an acceptance load test."""

import json
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path
from time import perf_counter

from sqlalchemy import text

from phisinglenai.observability.rollups import latency
from phisinglenai.observability.service import Telemetry
from tests.integration.test_access import identity
from tests.integration.test_operations import LIST, MON, ok
from tests.integration.test_orchestrator import case
from tests.integration.test_trace_detail import grant


def test_large_frozen_window_and_exact_lookup(case, identity, monkeypatch):
    """Exercise the real DB, authenticated routes and redaction using generated operations only."""
    _, headers = grant(case, identity, "SUPPORT")
    env = case.settings.env
    stream = Telemetry(case.db.runtime.engine, env=env)
    monkeypatch.setattr(stream, "_log", lambda _: None)
    start = datetime.now(UTC) - timedelta(hours=2)
    stop = start + timedelta(minutes=5)
    query = {"from": start.isoformat(), "to": stop.isoformat()}
    receipts = []
    rows = []
    targets = []

    def append(i):
        attempt = stream.start("analyze")
        attempt.access(True)
        attempt.finish(503, persist=False)
        # Pairs share a timestamp. The trace UUID must break every tie.
        at = start + timedelta(milliseconds=100 * (i // 2))
        targets.append((at, str(attempt.trace_id)))
        for event in attempt._events:
            event["occurred_at"] = at + timedelta(milliseconds=event["seq"])
            rows.append(event)
        receipts.append(dict(env=env, key=attempt.attempt_id, at=attempt._events[0]["occurred_at"]))

    def flush():
        with case.db.runtime.engine.begin() as db:
            db.execute(
                text("""INSERT INTO app.ops_ingress(attempt_id,env,operation,received_at)
                       VALUES (:key,:env,'analyze',:at)"""),
                receipts,
            )
        for i in range(0, len(rows), 90):
            assert stream._save(rows[i : i + 90])
        rows.clear()
        receipts.clear()

    for i in range(2001):
        append(i)
    flush()
    expected = [key for when, key in sorted(targets, reverse=True)]
    durations = {"summary": [], "search_first": [], "search_next": [], "detail": []}
    with case.client(requests_per_minute=400) as api:

        def get(kind, path, params=None):
            before = perf_counter()
            response = api.get(path, params=params, headers=headers)
            durations[kind].append(round((perf_counter() - before) * 1000, 2))
            return ok(response)

        stats = get("summary", MON + "/summary", query)
        assert stats["requests"] == stats["completed"] == stats["failures_before_p1"] == 2001
        assert stats["ingress"]["expected"] == stats["ingress"]["complete"] == 2001
        assert stats["ingress"]["events"] == 6003
        assert not stats["partial"]
        page_query = dict(query, limit=100)
        first = get("search_first", LIST, page_query)
        assert first["partial"] and len(first["items"]) == 100
        append(2002)
        flush()
        # A late arrival with an in-window timestamp cannot move a frozen page boundary.
        page = first
        visited = []
        while True:
            assert page["as_of"] == first["as_of"] and page["partial"]
            visited.extend(row["trace_id"] for row in page["items"])
            if page["next_cursor"] is None:
                break
            assert len(visited) < 2000
            page = get("search_next", LIST, dict(page_query, cursor=page["next_cursor"]))
        assert visited == expected[:2000]
        # Search by ID can still find the item outside the capped projection.
        narrow = get("search_first", LIST, dict(page_query, trace_id=expected[-1]))
        assert not narrow["partial"] and [r["trace_id"] for r in narrow["items"]] == [expected[-1]]
        for key in expected[::100]:
            detail = get("detail", LIST + "/" + key)
            assert detail["trace_id"] == key and len(detail["stages"]) == 3
        latest = get("summary", MON + "/summary", query)
        assert latest["requests"] == latest["ingress"]["expected"] == 2002
    if directory := os.getenv("M11_EVIDENCE_DIR"):
        # Deliberately omit timestamps, IDs, inputs, cursors, sessions, secrets and response bodies.
        evidence = dict(
            scenario="A-03",
            method="local_serial_testclient",
            attempts=2001,
            events=stats["ingress"]["events"],
            late_arrivals=1,
            page_limit=100,
            pages=len(durations["search_next"]) + 1,
            distinct=len(set(visited)),
            partial=first["partial"],
            exact_outside_cap=len(narrow["items"]),
            refreshed=latest["requests"],
            elapsed_ms={k: latency(v) for k, v in durations.items()},
        )
        folder = Path(directory)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "trace-window.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf8")
