"""Paired counterfactual: same HTTPS burst, varying only the number of principals."""

import json
import os
import secrets
import subprocess
from contextlib import ExitStack
from dataclasses import replace
from multiprocessing import get_context
from pathlib import Path
from socket import socket
from statistics import mean
from time import sleep

from steady import (
    Manifest,
    access_db,  # noqa: F401
    admin,  # noqa: F401
    busy_since,
    case,  # noqa: F401
    deploy,
    digest,
    grant,
    identity,  # noqa: F401
    percentiles,
    register,
    system_time,
)
from steady_service import https_gateway, listener

HERE = Path(__file__).resolve().parent


def summarize(run, edge, records):
    samples = []
    for r in run.pop("rows"):
        key = r["hash"]
        t = records[key]

        def ms(b, a, timings=t):
            return (timings[b] - timings[a]) / 1e6

        row = {
            "total": r["total"],
            "write": r["write"],
            "tls": r["connect"],
            "edge": edge[key],
            "api": ms("sent", "start"),
            "receipt_wait": ms("receipt_in", "receipt_start"),
            "receipt": ms("receipt_end", "receipt_in"),
            "body": ms("handler_start", "receipt_end"),
            "admission_wait": ms("handler_in", "handler_start"),
            "authorization": ms("access_checked", "handler_in"),
            "claim": ms("CLAIMED", "access_checked"),
            "snapshot": ms("snapshot_checked", "CLAIMED"),
            "deployment": ms("bundle_selected", "snapshot_checked"),
            "inference": ms("inference_finished", "bundle_selected"),
            "evidence": ms("route_decided", "inference_finished"),
            "save_p1": ms("COMPLETE", "route_decided"),
            "readback_response": ms("handler_end", "COMPLETE"),
            "finish": ms("sent", "handler_end"),
            "handler": ms("handler_end", "handler_in"),
            "sql_other": t.get("sql", 0) / 1e6,
            "quota_sql": t.get("quota", 0) / 1e6,
            "statements": t.get("calls", 0),
        }
        row["outside_api"] = row["total"] - row["api"]
        row["proxy"] = row["edge"] - row["api"]
        row["client_network"] = row["total"] - row["edge"]
        if os.getenv("PLA_PIN_DETAILS") == "1":
            assert (
                t["route_decided"]
                <= t["batch_start"]
                <= t["before_sync"]
                <= t["after_sync"]
                <= t["update_start"]
                <= t["update_done"]
                <= t["commit_start"]
                <= t["commit_done"]
                <= t["COMPLETE"]
            )
            row.update(
                before_batch=ms("batch_start", "route_decided"),
                enqueue=ms("before_sync", "batch_start"),
                checks_and_sync=ms("after_sync", "before_sync"),
                final_update=ms("update_done", "update_start"),
                driver_commit=ms("commit_done", "commit_start"),
                other_in_save=ms("update_start", "after_sync")
                + ms("commit_start", "update_done")
                + ms("COMPLETE", "commit_done"),
            )
        samples.append(row)
    assert len(samples) == 60
    fresh = sum(r["tls"] > 0 for r in samples)
    assert 0 < fresh < len(samples)
    samples.sort(key=lambda r: r["total"])

    def stats(data):
        return {k: round(mean(r[k] for r in data), 3) for k in samples[0]}

    return dict(
        run,
        **percentiles([r["total"] for r in samples]),
        n=60,
        fresh=fresh,
        means=stats(samples),
        slowest_six=stats(samples[-6:]),
        fresh_means=stats([r for r in samples if r["tls"]]),
        reused_means=stats([r for r in samples if not r["tls"]]),
    )


def wal(db):
    return db.execute(
        "SELECT wal_write,wal_sync,wal_write_time,wal_sync_time FROM pg_stat_wal"
    ).fetchone()


def wait_for_quota(fixture):
    # Twelve series exceed a single minute on a fast host. Wait outside
    # each complete burst. Never reset the counter or replay a failed POST.
    with fixture.db.owner.connect() as db:
        limit = db.execute(
            """
            SELECT used, extract(epoch FROM window_start + interval '1 minute' - clock_timestamp())
              FROM app.request_quota
             WHERE principal_id=%s AND window_start >= date_trunc('minute',clock_timestamp())
        """,
            (fixture.owner,),
        ).fetchone()
    if limit and limit[0] + 192 > 1200:
        pause = max(0.0, float(limit[1])) + 0.2
        sleep(pause)
        return round(pause, 2)
    return 0


def test_account_burst(case, admin, identity, tmp_path, monkeypatch):  # noqa: F811
    deploy(admin)
    root = Path(os.environ["M5_REPLAY_ROOT"])
    refs = json.loads((root / "reference.json").read_bytes())
    assert len(refs) == 12 and os.getenv("PLA_REPLAY_POOL") == "1"
    with case.db.owner.connect() as db:
        for option in ("fsync", "synchronous_commit", "track_wal_io_timing"):
            assert db.execute("SHOW " + option).fetchone()[0] == "on"
        for mode in ("B1", "B3"):
            raw = (root / f"run016-{mode}" / "manifest.json").read_bytes()
            manifest = Manifest.model_validate_json(raw)
            assert manifest.status == "RESEARCH_ONLY"
            register(db, manifest.identity(digest(raw)))
    settings = replace(
        case.settings, env="replay", model_root=str(root), requests_per_minute=1200
    )
    subjects = [case.owner] + [grant(case, identity, "USER")[0] for _ in range(29)]
    assert len(set(subjects)) == 30
    salt = secrets.token_hex(16)
    times = tmp_path / "gateway.jsonl"
    monkeypatch.setenv("PLA_ACCOUNT_DIAG", "1")
    monkeypatch.setenv("PLA_STUDY_SALT", salt)
    monkeypatch.setenv("PLA_STUDY_EDGE", str(times))
    # Counterbalance temporal drift. Keep the same six processes, API state,
    # identity, proxy and PG instance. Never change mode with requests in flight.
    arm = (
        get_context("spawn").Value("i", 0)
        if os.getenv("PLA_COMPARE_WIRE") == "1"
        else None
    )
    schedule = [(size, 2) for size in (1, 30, 30, 1, 1, 30)]
    if arm is not None:
        schedule = [(1, i) for i in (0, 1, 2, 2, 1, 0, 1, 2, 0, 0, 2, 1)]
    results = []
    with ExitStack() as stack:
        sockets = [stack.enter_context(socket()) for _ in range(6)]
        for index, sock in enumerate(sockets):
            sock.bind(("127.0.0.1", 0))
            work = tmp_path / f"service-{index}"
            work.mkdir()
            stack.enter_context(listener(case, settings, sock, work, 8, arm=arm))
        cert = tmp_path / "edge.pem"
        port, _ = stack.enter_context(
            https_gateway([s.getsockname()[1] for s in sockets], certificate=cert)
        )
        ca = cert.read_text(encoding="ascii")
        for accounts, index in schedule:
            if arm is not None:
                arm.value = index
                paused = wait_for_quota(case)
            sleep(0.55)
            base = system_time()
            sleep(0.5)
            idle = busy_since(base)
            users = [identity[1](sub) for sub in subjects[:accounts]]
            with case.db.owner.connect() as db:
                previous = wal(db)
            start = system_time()
            proc = subprocess.run(
                ["node", HERE / "account_client.mjs"],
                input=json.dumps(
                    {
                        "port": port,
                        "ca": ca,
                        "users": users,
                        "refs": [{"url": r["url"], "b1": r["b1"]} for r in refs],
                        "accounts": accounts,
                        "salt": salt,
                    }
                ).encode(),
                stdout=subprocess.PIPE,
                timeout=120,
                check=True,
            )
            data = json.loads(proc.stdout)
            data.update(before_cpu_pct=idle, during_cpu_pct=busy_since(start))
            sleep(1.1)
            with case.db.owner.connect() as db:
                delta = [
                    round(a - b, 3) for a, b in zip(wal(db), previous, strict=True)
                ]
            data["wal_per_series"] = dict(
                zip(["writes", "syncs", "write_ms", "sync_ms"], delta, strict=True)
            )
            if arm is not None:
                data["quota_pause_seconds"] = paused
                data["protocol"] = ["separate", "writes", "combined"][index]
            results.append(data)
    edge = {
        k: v for line in times.read_text().splitlines() for k, v in json.loads(line)
    }
    files = list(tmp_path.glob("service-*/account.json"))
    records = {k: v for p in files for k, v in json.loads(p.read_bytes()).items()}
    assert len(files) == 6 and len(edge) == len(records) == 192 * len(results)
    with case.db.owner.connect() as db:
        assert db.execute("SELECT count(*) FROM app.assessment").fetchone()[0] == len(
            records
        )
        assert db.execute(
            "SELECT count(*) FROM app.trace_event WHERE stage='request_finished'"
        ).fetchone()[0] >= len(records)
    summary = [summarize(r, edge, records) for r in results]
    name = "protocol.json" if arm is not None else "account.json"
    if os.getenv("PLA_PIN_DETAILS") == "1":
        name = "detail.json"
    (Path(os.environ["M12_EVIDENCE_DIR"]) / name).write_text(
        json.dumps(summary, indent=2)
    )

    connections = [r["fresh"] for r in summary]
    if arm is None:
        assert connections == [20] * 6, connections
    else:
        # Keep any extra handshakes visible. No sample here enters the SLO.
        for r in summary:
            expected = 10 if r["protocol"] != "combined" else 8
            assert r["means"]["statements"] == expected, r["means"]["statements"]
