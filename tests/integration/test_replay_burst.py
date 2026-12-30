"""Opt-in local replay. Fixed request counts, never a production load certificate."""

import json
import os
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from math import ceil
from pathlib import Path
from socket import socket
from time import perf_counter

import httpx

from phisinglenai.inference.bundle import Manifest, digest
from tests.integration.test_knowledge import admin, deploy
from tests.integration.test_model_replay import register
from tests.integration.test_operations import MON, window
from tests.integration.test_orchestrator import ANALYZE, case, identity, request
from tests.integration.test_trace_detail import grant


def measure(operation, concurrency, count):
    def timed(i):
        start = perf_counter()
        reply = operation(i)
        return (perf_counter() - start) * 1000, reply

    with ThreadPoolExecutor(concurrency) as pool:
        start = perf_counter()
        rows = list(pool.map(timed, range(count)))
        elapsed = perf_counter() - start
    timings = sorted(t for t, _ in rows)
    codes = Counter(reply.status_code for _, reply in rows)
    data = dict(concurrency=concurrency, n=count, elapsed_s=round(elapsed, 3), codes=dict(codes))
    for n in (50, 95, 99):
        data[f"p{n}_ms"] = round(timings[ceil(count * n / 100) - 1], 2)
    return data, [(i, r.json()) for i, (_, r) in enumerate(rows) if r.status_code == 200]


if os.getenv("M5_REPLAY_ROOT") and os.getenv("M12_BURST") == "1":

    def test_loopback_two_workers(case, admin, identity, tmp_path):
        from frontend.tests.test_assessment_browser import workers

        deploy(admin)
        root = Path(os.environ["M5_REPLAY_ROOT"])
        refs = json.loads((root / "reference.json").read_bytes())
        assert len(refs) == 12
        with case.db.owner.connect() as db:
            for mode in ("B1", "B3"):
                raw = (root / f"run016-{mode}" / "manifest.json").read_bytes()
                manifest = Manifest.model_validate_json(raw)
                assert manifest.status == "RESEARCH_ONLY"
                register(db, manifest.identity(digest(raw)))
        case.settings = replace(
            case.settings, env="replay", model_root=str(root), requests_per_minute=1200
        )
        support = [grant(case, identity, "SUPPORT")[1] for _ in range(10)]
        report = []
        path = Path(os.getenv("M12_EVIDENCE_DIR", "artifacts/runs/m12")) / "burst.json"
        path.parent.mkdir(exist_ok=True, parents=True)
        with socket() as left, socket() as right:
            for sock in (left, right):
                sock.bind(("127.0.0.1", 0))
            origins = [f"http://127.0.0.1:{sock.getsockname()[1]}" for sock in (left, right)]
            with (
                workers(case, case.settings, [left, right], tmp_path),
                httpx.Client(trust_env=False, timeout=20) as api,
            ):
                for mode in ("B1", "B3"):

                    # Keep the B3 load probe on B3 even when three text-only
                    # fixtures would now correctly fall back to B1.
                    pool = refs if mode == "B1" else [r for r in refs if not r["html"].startswith("<p>")]
                    assert len(pool) == (12 if mode == "B1" else 9)

                    def analyze(i):
                        ref = pool[(i % 12) % len(pool)]
                        body = request(url=ref["url"])
                        if mode == "B3":
                            body["html"] = ref["html"]
                        return api.post(
                            origins[(i + i // 12) % 2] + ANALYZE, json=body, headers=case.auth
                        )

                    baseline = [analyze(i).json() for i in range(12)]
                    for concurrency in (1, 10, 30):
                        row, results = measure(analyze, concurrency, 60)
                        row.update(
                            mode=mode,
                            html_bytes=sorted({len(r["html"].encode()) for r in pool})
                            if mode == "B3"
                            else [0],
                        )
                        report.append(row)
                        path.write_text(json.dumps(report, indent=2), encoding="utf8")
                        assert len({r["assessment_id"] for _, r in results}) == len(results)
                        for i, r in results:
                            base = baseline[i % 12]
                            assert r["mode"] == base["mode"] == mode
                            assert r["versions"] == base["versions"]
                            assert r["labels"] == base["labels"] and r["route"] == base["route"]
                            assert abs(r["p1"]["score"] - base["p1"]["score"]) <= 1e-6
                        row.update(parity=len(results))
                query = window()

                def dashboard(i):
                    return api.get(
                        origins[i % 2] + MON + "/summary", params=query, headers=support[i % 10]
                    )

                row, stats = measure(dashboard, 10, 30)
                report.append(dict(row, mode="SUPPORT", accounts=10))
                path.write_text(json.dumps(report, indent=2), encoding="utf8")
                assert len(stats) == 30
                expected = 24 + sum(r["parity"] for r in report[:-1])
                assert all(r["assessments"] == expected for _, r in stats)
                assert expected == 384, "Not all assessment operations succeeded"
