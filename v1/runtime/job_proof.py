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
        if any(r.get("admission_probe", 0) for r in batch):
            continue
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


def read_steady(path):
    require(json.loads((path / "suite.json").read_bytes()) == {"stage": "steady", "passed": True})
    rows = json.loads((path / "steady.json").read_bytes())
    require([r["users"] for r in rows] == [10, 20, 30])
    require(
        all(
            r["n"] == r["paired_ingress"] == r["terminal"] == r["correct"]
            and r["transport"] == "HTTPS edge"
            and r["fsync"] == "on"
            for r in rows
        )
    )
    return rows


def trace_evidence(folder, after):
    if not after:
        require("4 failed" in (folder / "test.log").read_text(encoding="utf8"))
    results = {}
    for name, code in [
        ("lock", "55P03"),
        ("slow", "57014"),
        ("persistent_lock", "55P03"),
        ("permanent", "23514"),
    ]:
        data = (
            folder[name]
            if after
            else json.loads((folder / ("trace-fault-" + name + ".json")).read_bytes())
        )
        recovered = int(after and name in ("lock", "slow"))
        require(
            data
            == {
                "states": [code] * (2 if after and name == "persistent_lock" else 1),
                "stages": ["request_received"]
                + (["access_checked", "request_finished"] if recovered else []),
                "ingress": 1,
                "losses": 1 - recovered,
                "recovered": recovered,
            }
        )
        results[name] = data
    if after:
        for name in ["ack-ingress", "ack-receipt", "ack-terminal"]:
            data = folder[name]
            require(data == {"committed": 1, "count": 3, "ingress": 1, "losses": 0})
            results[name] = data
    return results


def summarize(args, *, durable=False):
    require(stack.ISOLATED)
    root = stack.HERE.parent
    digest = hashlib.sha256((stack.APP / ".v1-files.json").read_bytes()).hexdigest()
    name = "p0-queue-evidence.json" if durable else "p0-financial-evidence.json"
    if durable and getattr(args, "shared", False):
        name = "p0-shared-evidence.json"
    evidence = json.loads((root / name).read_bytes())
    require(stack.status() and stack.read("built.json")["manifest"] == stack.build_id())
    require(digest == evidence["build_sha256"])
    require(evidence["browser_db"] == "pg16" and evidence["xai_db"] == "pg18")
    require(not stack.gemini_active())
    require(stack.read("api-profile.json").get("build") == stack.build_id())
    for version in ("pg16", "pg18"):
        gate = evidence[version]
        require(gate["operations"] == 60 and len(gate["scenarios"]) == 26)
        require(trace_evidence(gate["trace_faults"], True) == gate["trace_faults"])
        require(all(r["parity"] == r["n"] == 60 and r["users"] == 30 for r in gate["burst"][:6]))
    cases = stack.read("financial-cases.json")
    require(not cases["networkLeaks"] and cases["extra_sends"] == 0)
    require(
        cases["financialRegression"]
        == {
            "INVEST": 16,
            "RECOVERY": 17,
            "edit": 20,
            "withdraw": 13,
            "unchangedP1": 33,
            "matched": 33,
            "noRepeat": 33,
            "citations": 53,
            "idempotent": 33,
        }
    )
    probe = stack.read("probe.json")
    require(cases["build"] == probe["build"] == stack.build_id())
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
        probe["financial"]
        == [
            {
                "topic": topic,
                "start": start,
                "keep": keep,
                "change": change,
                "confirmations": 4,
                "duplicate": 0,
                "withdrawn": True,
            }
            for topic, start, keep, change in (
                ("INVEST", "FEE_DEDUCT", "DISPLAY", "FEE_EXTRA"),
                ("RECOVERY", "ACCESS_GIVEN", "FEE_UNPAID", "ACCESS_DENIED"),
            )
        ]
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
    edits = results["job-replay"]["scores"]
    require(edits["previous"]["total"]["correct"] == 447 and edits["current"]["total"]["correct"] == 480)
    for sc in edits["current"].values():
        require(
            sc["correct"] == sc["no_repeat_on_accept"]
            and sc["correct"] + sc.get("no_proposal", 0) == sc["n"]
        )
    steady = []
    edge = hashlib.sha256((stack.HERE / "edge.mjs").read_bytes()).hexdigest()
    for path in args.steady:
        metadata = json.loads((path / "build.json").read_bytes())
        require(metadata["build"] == digest and metadata["edge"] == edge and metadata["db"] == "pg18")
        require(json.loads((path / "suite.json").read_bytes()) == {"stage": "steady", "passed": True})
        data = json.loads((path / "steady.json").read_bytes())
        require([r["users"] for r in data] == [10, 20, 30])
        require(all(r["users"] * 20 == r["correct"] == r["terminal"] == r["n"] for r in data))
        require(all(r["trace"]["complete"] == r["paired_ingress"] == r["n"] for r in data))
        require(not any(r.get("admission_probe", False) for r in data))
        if durable:
            require(all(r.get("durable_journal") is True for r in data))
        require(all(r["analysis_per_worker"] == 2 for r in data))
        require(not list(path.glob("db-errors-*.jsonl")))
        steady.append(data)
    https = []
    with stack.psycopg.connect(stack.dsn("postgres")) as db:
        for path in args.https:
            data = json.loads(path.read_bytes())
            require(data["build"] == stack.build_id())
            require(data["extra_sends"] == 0 and data["workers"] == 6 and data["networkLeaks"] == 0)
            require(data["b1_stages"]["request_finished"]["n"] == 192)
            require(
                [(r["mode"], r["parallel"], r["n"]) for r in data["samples"]]
                == [(m, p, 60) for m in ("B1", "B3") for p in (1, 10, 30)]
            )
            data["b1_trace_ms"] = stage_samples(db, data)
            https.append(data)
        collector = db.execute("""
            SELECT h.invalid_events, h.partial, s.status
              FROM app.ops_heartbeat h JOIN app.ops_signal s ON s.env=h.env
             WHERE h.env='replay' AND s.rule='COLLECTOR_STALE'
        """).fetchone()
        require(collector is not None)
        backend = db.execute("SELECT current_setting('fsync'),current_setting('synchronous_commit')").fetchone()
        require(backend == ("on", "on"))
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
        "edge_sha256": edge,
        "mode": "local synthetic replay, no external generation",
        "b1_latency": latency_gate(evidence["pg16"]["burst"], baselines, steady, https),
        "pg18_before": json.loads(
            (root / ("p0-financial-evidence.json" if durable else "p0-job-evidence.json")).read_bytes()
        )["pg18"]["burst"],
        "previous_steady": read_steady(args.before),
        "trace_faults_before": trace_evidence(args.old_faults, False),
        "trace_faults_after": {
            version: evidence[version]["trace_faults"] for version in ("pg16", "pg18")
        },
        "pg18_after": baselines,
        "profile_note": "Instrumented runs in argument order. Use the uninstrumented client runs for the SLO.",
        "profile": [profile(p) for p in args.profile],
        "pg18_steady": steady,
        "incomplete_steady": [incomplete_traces(p) for p in args.incomplete_steady],
        "https": https,
        "pg15_probe": probe,
        "pg15_financial_cases": cases,
        "rag": rag,
        "archived_full_dialogues": old,
        **results,
        "restore": restore,
        "queue": {k: v for k, v in queue.items() if k != "at"},
        "recent_heartbeat": True,
        "pg15_fsync_synchronous_commit": list(backend),
        "collector": {"invalid": collector[0], "partial": collector[1], "signal": collector[2]},
        "incidents": incidents,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("before", type=Path)
    parser.add_argument("--old-faults", type=Path, required=True)
    parser.add_argument("--after", type=Path, nargs="+", default=[])
    parser.add_argument("--profile", type=Path, nargs="+", default=[])
    for name in ("steady", "https"):
        parser.add_argument("--" + name, type=Path, nargs="+", required=True)
    parser.add_argument("--incomplete-steady", type=Path, nargs="+", default=[])
    parser.add_argument("--require-slo", action="store_true")
    opts = parser.parse_args()
    result = summarize(opts)
    (stack.HERE.parent / "p0-financial-live.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf8", newline="\n"
    )

    gate = result["b1_latency"]
    print("B1 levels at or above 150 ms:", len(gate["failed_levels"]), "/", gate["tested_levels"])
    if opts.require_slo and (not gate["passed"] or result["incomplete_steady"]):
        raise SystemExit(2)
