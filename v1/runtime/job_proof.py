"""Cross-check JOB, API, latency, live queue, source and restore receipts. No raw turns."""

import argparse
import hashlib
import json
import re
from pathlib import Path

import guided_eval
import job_eval
import job_replay
import stack
from latency_summary import profile, stage_samples
from proof import burst, require


def latency_gate(pg16, pg18, steady, https):
    # Keep experimental process counts and forced plans visible, but never
    # substitute them for normal traffic. Require one complete durable TLS run.
    samples = []
    for db, batches in (("pg16", [pg16]), ("pg18", pg18)):
        for i, batch in enumerate(batches, 1):
            rows = [r for r in batch if r["mode"] == "B1" and r["concurrency"] in (10, 30)]
            require([r["concurrency"] for r in rows] == [10, 30])
            samples.extend((f"{db}-burst-{i}", r["concurrency"], r["p95_ms"]) for r in rows)
    methods = set()
    for i, batch in enumerate(steady, 1):
        first = batch[0]
        if first["workers"] != 6 or first["pool"] != 8 or first.get("plan", "auto") != "auto":
            continue
        transport = first.get("transport", "HTTP")
        require([r["users"] for r in batch] == [10, 20, 30])
        require(
            all(
                r["workers"] == 6
                and r["pool"] == 8
                and r.get("plan", "auto") == "auto"
                and r.get("transport", "HTTP") == transport
                for r in batch
            )
        )
        if transport == "HTTPS edge":
            require(
                all(
                    r["fsync"] == r["synchronous_commit"] == "on" and r["paired_ingress"] == r["n"]
                    for r in batch
                )
            )
        methods.add(transport)
        samples.extend((f"pg18-steady-{i}", r["users"], r["client"]["p95_ms"]) for r in batch)
    require(methods == {"HTTP", "HTTPS edge"} and https and pg18)
    for i, batch in enumerate(https, 1):
        rows = [r for r in batch["samples"] if r["mode"] == "B1" and r["parallel"] in (10, 30)]
        require([r["parallel"] for r in rows] == [10, 30])
        samples.extend((f"pg15-same-user-{i}", r["parallel"], r["p95_ms"]) for r in rows)
    require(all(0 < ms < float("inf") for _, _, ms in samples))
    failures = [
        {"run": name, "parallel": level, "p95_ms": ms} for name, level, ms in samples if ms >= 150
    ]
    return {
        "limit_ms_exclusive": 150,
        "tested_levels": len(samples),
        "passed": not failures,
        "failed_levels": failures,
    }


def incomplete_traces(folder):
    # Older harnesses aborted before emitting the affected level. Preserve
    # counts from pytest without retaining paths, exception text or identifiers.
    require(not (folder / "suite.json").exists())
    partial = json.loads((folder / "steady.json").read_bytes())
    log = (folder / "test.log").read_text(encoding="utf8")
    require("assert len(traces) == n" in log)
    found = re.findall(r"(?m)^E +assert \((\d+) == (\d+)\)", log)
    require(len(found) == 1)
    actual, expected = map(int, found[0])
    users, rem = divmod(expected, 20)
    require(not rem and 0 <= actual < expected and users in (10, 20, 30))
    require([r["users"] for r in partial] == [u for u in (10, 20, 30) if u < users])
    return {
        "completed_levels": partial,
        "users": users,
        "expected": expected,
        "terminal": actual,
        "status": "incomplete",
        "cause": "unknown",
    }


def summarize(args):
    root = stack.HERE.parent
    digest = hashlib.sha256((stack.APP / ".v1-files.json").read_bytes()).hexdigest()
    evidence = json.loads((root / "p0-job-evidence.json").read_bytes())
    require(stack.status() and stack.read("built.json")["manifest"] == stack.build_id())
    require(digest == evidence["build_sha256"])
    for version in ("pg16", "pg18"):
        gate = evidence[version]
        require(gate["operations"] == 60 and len(gate["scenarios"]) == 26)
        require(all(r["parity"] == r["n"] == 60 and r["users"] == 30 for r in gate["burst"][:6]))
    probe = stack.read("probe.json")
    require(
        len(set(probe["accounts"])) == 7 and probe["unauthorized"] == 22 and not probe["networkLeaks"]
    )
    require(len(probe["guided"]) == 12 and probe["manual"] == ["PART_PAID", "CHANGED"])
    require(
        probe["jobFlow"]
        == {
            "distinctTurns": 2,
            "rejectedUnrelated": 2,
            "duplicateProposals": 0,
            "cancelledNext": 1,
            "final": ["PART_PAID+CHANGED", "PART_PAID+SAME"],
        }
    )
    require(
        probe["trace_audited"]
        and probe["revoked_ticket"]
        and probe["marker_tables"] == 4
        and not probe["dispatch_ledger"]
    )
    require(probe["monitoring"]["traceStages"] == 11 and probe["monitoring"]["traceRedacted"])
    require(probe["workerFailure"] == "manual" and probe["unknown"] == "GENERAL")
    rag = stack.read("reference.json")
    restore = stack.read("restore.json")
    require(probe["review"]["levels"] == rag["levels"] == {"DIRECT_DRAFT": 24} and rag["verified"] == 29)
    require(
        len(rag["rejected"]) == 13
        and restore["checks"] == 23
        and restore["result"] == "MATCH"
        and restore["drift"] == "BLOCKED"
    )
    require(restore["review_archive"] == {k: v for k, v in rag.items() if k != "rejected"})
    queue = stack.read("queue.json")
    require(queue["ok"] and not queue["pending"] and not queue["blocked"])
    old = stack.read("rag-replay.json")
    require(old["families"] == 240 and old["total"]["samples"] == 480)
    results = {}
    for key, func in [
        ("guided-eval", guided_eval.run),
        ("job-eval", job_eval.run),
        ("job-replay", job_replay.evaluate),
    ]:
        results[key] = func()
        require(results[key] == stack.read(key + ".json"))
        if "errors" in results[key]:
            require(not any(r["arm"] == "current" for r in results[key]["errors"]))
    for sc in results["job-replay"]["scores"]["current"].values():
        require(
            sc["correct"] == sc["no_repeat_on_accept"]
            and sc["correct"] + sc.get("no_proposal", 0) == sc["n"]
        )
    steady = []
    for path in args.steady:
        require(json.loads((path / "suite.json").read_bytes()) == {"stage": "steady", "passed": True})
        data = json.loads((path / "steady.json").read_bytes())
        require([r["users"] for r in data] == [10, 20, 30])
        require(all(r["users"] * 20 == r["correct"] == r["terminal"] == r["n"] for r in data))
        require(all("paired_ingress" not in r or r["paired_ingress"] == r["n"] for r in data))
        require(not list(path.glob("db-errors-*.jsonl")))
        steady.append(data)
    https = []
    with stack.psycopg.connect(stack.dsn("postgres")) as db:
        for path in args.https:
            data = json.loads(path.read_bytes())
            require(data["extra_sends"] == 0 and data["workers"] == 6 and data["networkLeaks"] == 0)
            require(data["b1_stages"]["request_finished"]["n"] == 192)
            require(
                [(r["mode"], r["parallel"], r["n"]) for r in data["samples"]]
                == [(m, p, 60) for m in ("B1", "B3") for p in (1, 10, 30)]
            )
            data["b1_trace_ms"] = stage_samples(db, data)
            https.append(data)
        incidents = db.execute("""
            SELECT rule,state,severity FROM app.ops_incident WHERE env='replay'
            AND state<>'RESOLVED' ORDER BY rule
        """).fetchall()
        require(
            db.execute("SELECT count(*) FROM app.context_outbox WHERE delivered_at IS NULL").fetchone()[0]
            == 0
        )
        require(
            db.execute(
                "SELECT EXISTS (SELECT 1 FROM app.ops_heartbeat WHERE env='replay' AND completed_at>now()-interval '90s')"
            ).fetchone()[0]
        )
    baselines = [evidence["pg18"]["burst"]] + [burst(p) for p in args.after]
    require(
        all(
            len(rows) == 7
            and all(
                (r["mode"], r["concurrency"], r["parity"], r["users"]) == (m, n, 60, 30)
                for r, (m, n) in zip(
                    rows[:6], [(m, n) for m in ("B1", "B3") for n in (1, 10, 30)], strict=True
                )
            )
            for rows in baselines
        )
    )
    require(restore["llm_reservation"] == restore["ops_delivery"] == 0)
    return {
        "build_sha256": digest,
        "ui_sha256": stack.build_id(),
        "mode": "local synthetic replay, no external generation",
        "b1_latency": latency_gate(evidence["pg16"]["burst"], baselines, steady, https),
        "pg18_before": burst(args.before),
        "pg18_after": baselines,
        "profile_note": "Instrumented runs in argument order. Use the uninstrumented client runs for the SLO.",
        "profile": [profile(p) for p in args.profile],
        "pg18_steady": steady,
        "incomplete_steady": [incomplete_traces(p) for p in args.incomplete_steady],
        "https": https,
        "pg15_probe": probe,
        "rag": rag,
        "archived_full_dialogues": old,
        **results,
        "restore": restore,
        "queue": {k: v for k, v in queue.items() if k != "at"},
        "recent_heartbeat": True,
        "incidents": incidents,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("before", type=Path)
    parser.add_argument("--after", type=Path, nargs="+", default=[])
    for name in ("profile", "steady", "https"):
        parser.add_argument("--" + name, type=Path, nargs="+", required=True)
    parser.add_argument("--incomplete-steady", type=Path, nargs="+", default=[])
    parser.add_argument("--require-slo", action="store_true")
    opts = parser.parse_args()
    result = summarize(opts)
    (stack.HERE.parent / "p0-job-live.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf8", newline="\n"
    )

    gate = result["b1_latency"]
    print("B1 levels at or above 150 ms:", len(gate["failed_levels"]), "/", gate["tested_levels"])
    if opts.require_slo and (not gate["passed"] or result["incomplete_steady"]):
        raise SystemExit(2)
