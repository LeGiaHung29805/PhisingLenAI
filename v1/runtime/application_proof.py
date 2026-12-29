"""Reduce live V1 checks to nonidentifying, cross-checked release evidence."""

import argparse
import hashlib
import json
from pathlib import Path

import stack
from proof import burst, require


def summarize(args):
    digest = hashlib.sha256((stack.APP / ".v1-files.json").read_bytes()).hexdigest()
    require(stack.status() and stack.gemini_active())
    evidence = "p0-guided-evidence.json" if args.guided else "p0-app-evidence.json"
    require(json.loads((stack.HERE.parent / evidence).read_bytes())["build_sha256"] == digest)
    probe = stack.read("probe.json")
    gemini = stack.read("gemini.json")
    replay = stack.read("rag-replay.json")
    rag = stack.read("reference.json")
    restore = stack.read("restore.json")
    queue = stack.read("queue.json")
    workers = len(stack.PUBLIC["ports"])
    capacity = stack.read(f"capacity-{workers}.json")
    supplemental = {}
    if args.guided:
        from latency_summary import profile

        require(len(probe["guided"]) == 12 and probe["manual"] == ["PART_PAID", "CHANGED"])
        require(probe["shortReply"] == {"initial": "SAME", "answer": "PART_PAID", "abstained": 2})
        require(
            probe["review"]["levels"] == rag["levels"] == {"DIRECT_DRAFT": 24}
            and len(rag["revised"]) == 5
        )
        require(probe["review"]["linkedFiles"] == rag["linked"])
        loads = [json.loads(p.read_bytes()) for p in args.loads] + [stack.read("gemini-load.json")]
        require([sum(w["size"] for w in r["waves"]) for r in loads] == [14, 10, 30])
        for run in loads:
            require(
                run["model"] == "gemini-3.5-flash-lite" and run["restored"] and not run["networkLeaks"]
            )
            require(run["success"] == run["sent"] == run["gateway"]["n"] and not run["missing_tokens"])
            require(
                run["success"] + run["statuses"].get("CANCELLED", 0)
                == sum(w["size"] for w in run["waves"])
            )
        require(all(r["workers"] == workers and r["manifest"] == stack.build_id() for r in loads[1:]))
        from guided_eval import run as check_language

        diagnostic = check_language()
        require(diagnostic == stack.read("guided-eval.json"))
        require(not any(r["arm"] == "current" for r in diagnostic["errors"]))
        waits = stack.read(f"waits-{workers}.json")
        require(waits["extra_sends"] == 0 and len(waits["samples"]) == 3)
        require(
            all(
                r["observations"] == sum(r["backend_state_counts"].values()) > 0 for r in waits["samples"]
            )
        )
        supplemental = {
            "gemini_loads": loads,
            "pg15_observations": waits,
            "pg15_before_statistics": json.loads(args.initial_waits.read_bytes())
            if args.initial_waits
            else None,
            "pg15_statistics": stack.read("plan-statistics.json") if args.initial_waits else None,
            "profiles": [profile(p) for p in args.profile],
            "language_regression": diagnostic,
        }
    require(probe["review"]["mobile"] and probe["unauthorized"] == 22 and probe["dispatch_ledger"] == 0)
    require(probe["trace_audited"] and probe["revoked_ticket"] and probe["marker_tables"] == 4)
    require(
        len(set(probe["guides"])) == 12 and not probe["networkLeaks"] and probe["unknown"] == "GENERAL"
    )
    require(
        gemini["react"]
        and gemini["restored"]
        and gemini["explain"]["reread"]
        and gemini["explain"]["p1"]
        and gemini["explain"]["replay"]
        and gemini["local"] == 3
    )
    require(
        gemini["status"] == "SUCCESS"
        and gemini["sends"] == 1
        and gemini["validated"]
        and not gemini["late"]
    )
    require(replay["families"] == 240 and replay["total"]["samples"] == 480)
    require(restore["checks"] == 23 and restore["result"] == "MATCH" and restore["drift"] == "BLOCKED")
    require(restore["review_archive"] == {k: v for k, v in rag.items() if k != "rejected"})
    require(
        len(rag["rejected"]) == (13 if args.guided else 11)
        and rag["steps"] == 24
        and rag["verified"] == 29
    )
    require(queue["ok"] and not queue["blocked"] and not queue["pending"])
    require(capacity["extra_sends"] == 0 and capacity["b1_stages"]["request_finished"]["n"] == 192)
    other = [json.loads(p.read_bytes()) for p in args.additional]
    for run in [*other, capacity]:
        if args.guided:
            require(
                run["extra_sends"] == 0
                and all(r["fresh"]["n"] + r["reused"]["n"] == r["n"] for r in run["samples"])
            )
        require(run["workers"] == workers and run["networkLeaks"] == 0 and len(run["samples"]) == 6)
        require(
            {(r["mode"], r["parallel"], r["n"]) for r in run["samples"]}
            == {(m, p, 60) for m in ("B1", "B3") for p in (1, 10, 30)}
        )
    with stack.psycopg.connect(stack.dsn("postgres")) as db:
        if args.guided:
            from latency_summary import stage_samples

            for measurement in [*other, capacity]:
                measurement["b1_trace_ms"] = stage_samples(db, measurement)
        received = db.execute("""
            SELECT status,sent_count,tokens,elapsed_ms,validated,late FROM app.llm_reservation
            LEFT JOIN app.ops_delivery USING (assessment_id)
            WHERE purpose='EXPLAIN' AND model_version='gemini-3.5-flash-lite'
            ORDER BY sent_at
        """).fetchall()
        require(len(received) == restore["llm_reservation"])
        require(sum(row[1] for row in received) == restore["ops_delivery"])
        if args.guided:
            # Validate each actual send and each local back-pressure refusal.
            require(
                sum(x[0] == "CANCELLED" for x in received)
                >= sum(l["statuses"].get("CANCELLED", 0) for l in loads)
            )
            require((gemini["tokens"], gemini["elapsed_ms"]) in [x[2:4] for x in received])
        require(
            all(
                (s == "SUCCESS" and count == 1 and valid and not late)
                or (args.guided and s == "CANCELLED" and count == 0 and valid is None)
                for s, count, _, _, valid, late in received
            )
        )
        if not args.guided:
            require((gemini["tokens"], gemini["elapsed_ms"]) == received[-1][2:4])
        require(
            db.execute("SELECT count(*) FROM app.context_outbox WHERE delivered_at IS NULL").fetchone()[0]
            == 0
        )
        incidents = db.execute("""
          SELECT rule,state,severity FROM app.ops_incident WHERE env='replay' AND state<>'RESOLVED'
          ORDER BY rule
        """).fetchall()
    return {
        "build_sha256": digest,
        "scope": "workstation / replay / synthetic",
        "pg18": {"before": burst(args.baseline), "after": burst(args.current)},
        **(supplemental if args.guided else {"deployment_checks": stack.read("deployment-timing.json")}),
        "https_runs": [*other, capacity],
        "https_probe": probe,
        "gemini_last_probe": gemini,
        "gemini_all_runs": {
            "calls": sum(x[1] for x in received),
            "reserved": len(received),
            "tokens": sum(x[2] or 0 for x in received),
            "elapsed_ms": [x[3] for x in received if x[1]],
        },
        "restore": restore,
        "rag": rag,
        "rag_replay": replay,
        "queue": {k: v for k, v in queue.items() if k != "at"},
        "incidents": incidents,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("baseline", type=Path)
    parser.add_argument("current", type=Path)
    parser.add_argument("--additional", nargs="*", type=Path, default=[])
    parser.add_argument("--guided", action="store_true")
    parser.add_argument("--profile", type=Path, nargs="*", default=[])
    parser.add_argument("--loads", type=Path, nargs="*", default=[])
    parser.add_argument("--initial-waits", type=Path)
    args = parser.parse_args()
    out = stack.HERE.parent / ("p0-guided-live.json" if args.guided else "p0-live-evidence.json")
    out.write_text(
        json.dumps(summarize(args), ensure_ascii=False, indent=2) + "\n", encoding="utf8", newline="\n"
    )
