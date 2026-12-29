"""Supplementary B1 load. Independent users reuse their own HTTP connections.

Keep the original M12 burst gate intact. One in-flight POST per user and no
sleep, retries, dropped samples or changes to the API transaction settings.
"""

import json
import os
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from dataclasses import replace
from http.client import HTTPConnection, HTTPSConnection
from math import ceil
from pathlib import Path
from socket import socket
from threading import Barrier
from time import perf_counter, sleep

from steady_service import https_gateway, listener

from phisinglenai.inference.bundle import Manifest, digest
from tests.integration.conftest import access_db
from tests.integration.test_knowledge import admin, deploy
from tests.integration.test_model_replay import register
from tests.integration.test_orchestrator import ANALYZE, case, identity, request
from tests.integration.test_trace_detail import grant


def assert_assembled_fixture():
    import inspect

    runtime = Path.cwd().resolve()
    if not (runtime / ".v1-files.json").is_file():
        raise ValueError("Assemble V1 and run from the assembled application")
    for value in (access_db, admin, case, identity, register, grant, Manifest):
        if not Path(inspect.getfile(inspect.unwrap(value))).resolve().is_relative_to(runtime):
            raise ValueError("Unexpected fixture outside the V1 build")


assert_assembled_fixture()


def percentiles(values):
    ordered = sorted(values)
    return {f"p{p}_ms": round(ordered[ceil(len(ordered) * p / 100) - 1], 2) for p in (50, 95, 99)}


def test_individual_connections(case, admin, identity, tmp_path):
    deploy(admin)
    root = Path(os.environ["M5_REPLAY_ROOT"])
    refs = json.loads((root / "reference.json").read_bytes())
    assert len(refs) == 12
    tls = os.getenv("PLA_STEADY_TLS") == "1"
    with case.db.owner.connect() as db:
        fsync = db.execute("SHOW fsync").fetchone()[0]
        synchronous = db.execute("SHOW synchronous_commit").fetchone()[0]
        if tls:
            assert fsync == synchronous == "on"
        for mode in ("B1", "B3"):
            raw = (root / f"run016-{mode}" / "manifest.json").read_bytes()
            manifest = Manifest.model_validate_json(raw)
            assert manifest.status == "RESEARCH_ONLY"
            register(db, manifest.identity(digest(raw)))
    settings = replace(case.settings, env="replay", model_root=str(root), requests_per_minute=1200)
    subjects = [case.owner] + [grant(case, identity, "USER")[0] for _ in range(29)]
    assert len(set(subjects)) == 30
    report = []
    count = int(os.environ.get("PLA_TEST_WORKERS", "6"))
    assert count in (2, 4, 6, 10)
    with ExitStack() as stack:
        sockets = [stack.enter_context(socket()) for _ in range(count)]
        for s in sockets:
            s.bind(("127.0.0.1", 0))
        # Start one at a time on shared workstations. All listeners must
        # already be ready before the first baseline request. Keep the
        # original service settings, runtime grants and trace assertions.
        width = int(os.getenv("PLA_TEST_POOL", "8"))
        assert width in (4, 5, 8, 10, 16) and count * width <= 80
        startup = []
        for index, sock in enumerate(sockets):
            work = tmp_path / f"service-{index}"
            work.mkdir()
            startup.append(stack.enter_context(listener(case, settings, sock, work, width)))

        if tls:
            ports = [s.getsockname()[1] for s in sockets]
            secure_port, verify = stack.enter_context(https_gateway(ports))

        # Provision the same synthetic identities after cold process startup,
        # just as users log in before a series. No retry after sending.
        users = [identity[1](subject) for subject in subjects]

        def channel(i):
            if tls:
                return HTTPSConnection("127.0.0.1", secure_port, timeout=20, context=verify)
            return HTTPConnection("127.0.0.1", sockets[i % count].getsockname()[1], timeout=20)

        def post(conn, i, idx):
            body = json.dumps(request(url=refs[idx]["url"])).encode()
            before = perf_counter()
            conn.request("POST", ANALYZE, body, headers={**users[i], "Content-Type": "application/json"})
            response = conn.getresponse()
            assert response.status == 200
            reply = json.loads(response.read())
            elapsed = (perf_counter() - before) * 1000
            assert reply["mode"] == "B1" and abs(reply["p1"]["score"] - refs[idx]["b1"]) <= 1e-6
            return reply, elapsed

        baseline = []
        for i in range(12):
            conn = channel(i)
            try:
                baseline.append(post(conn, i, i)[0])
            finally:
                conn.close()

        for level in (10, 20, 30):
            users = [identity[1](subject) for subject in subjects[:level]]
            gate = Barrier(level, timeout=20)

            def lane(i, gate=gate):
                conn = channel(i)
                try:
                    records = []
                    gate.wait()
                    for turn in range(20):
                        idx = (turn + i) % 12
                        result, ms = post(conn, i, idx)
                        assert all(result[k] == baseline[idx][k] for k in ["route", "labels", "versions"])
                        records.append((result["assessment_id"], result["trace_id"], ms))
                    return records
                finally:
                    conn.close()

            with ThreadPoolExecutor(level) as pool:
                started = perf_counter()
                parts = list(pool.map(lane, range(level)))
                took = perf_counter() - started
            rows = [r for group in parts for r in group]
            n = 20 * level
            assert n == len(rows) == len({r[0] for r in rows}) == len({r[1] for r in rows})
            with case.db.owner.connect() as db:
                for _ in range(50):
                    traces = db.execute(
                        """
                        SELECT t.duration_ms, t.trace_id, EXISTS(
                            SELECT FROM app.ops_ingress i WHERE i.attempt_id=t.attempt_id
                        ) FROM app.trace_event t
                        WHERE t.stage='request_finished' AND t.trace_id=ANY(%s::uuid[])
                    """,
                        ([r[1] for r in rows],),
                    ).fetchall()
                    if len(traces) == n:
                        break
                    sleep(0.05)
            verified = {str(t[1]) for t in traces if t[0] is not None and t[2]}
            report.append(
                {
                    "users": level,
                    "workers": count,
                    "pool": width,
                    "transport": "HTTPS edge" if tls else "HTTP",
                    "fsync": fsync,
                    "synchronous_commit": synchronous,
                    "plan": "generic" if os.getenv("PLA_STEADY_GENERIC") == "1" else "auto",
                    "startup_s": startup,
                    "n": n,
                    "elapsed_s": round(took, 3),
                    "correct": len(rows),
                    "terminal": len(traces),
                    "paired_ingress": len(verified),
                    "client": percentiles(r[2] for r in rows),
                    "server": percentiles(r[0] for r in traces)
                    if len(traces) == n and len(verified) == n
                    else None,
                    "first_request": percentiles(part[0][2] for part in parts),
                    "subsequent": percentiles(r[2] for part in parts for r in part[1:]),
                }
            )
            out = Path(os.environ["M12_EVIDENCE_DIR"]) / "steady.json"
            out.write_text(json.dumps(report, indent=2), encoding="utf8")

            assert len(traces) == n and verified == {r[1] for r in rows}
