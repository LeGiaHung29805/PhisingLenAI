"""Reduce live V1 checks to nonidentifying, cross-checked release evidence."""

import argparse
import hashlib
import json
from pathlib import Path

import stack
from proof import burst, require


def summarize():
    parser = argparse.ArgumentParser()
    parser.add_argument("baseline", type=Path)
    parser.add_argument("current", type=Path)
    parser.add_argument("--additional", nargs="*", type=Path, default=[])
    args = parser.parse_args()
    digest = hashlib.sha256((stack.APP / ".v1-files.json").read_bytes()).hexdigest()
    require(stack.status() and stack.gemini_active())
    require(
        json.loads((stack.HERE.parent / "p0-app-evidence.json").read_bytes())["build_sha256"] == digest
    )
    probe = stack.read("probe.json")
    gemini = stack.read("gemini.json")
    replay = stack.read("rag-replay.json")
    rag = stack.read("reference.json")
    restore = stack.read("restore.json")
    queue = stack.read("queue.json")
    capacity = stack.read("capacity-2.json")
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
    require(len(rag["rejected"]) == 11 and rag["steps"] == 24 and rag["verified"] == 29)
    require(queue["ok"] and not queue["blocked"] and not queue["pending"])
    require(capacity["extra_sends"] == 0 and capacity["b1_stages"]["request_finished"]["n"] == 192)
    other = [json.loads(p.read_bytes()) for p in args.additional]
    for run in [*other, capacity]:
        require(run["workers"] == 2 and run["networkLeaks"] == 0 and len(run["samples"]) == 6)
        require(
            {(r["mode"], r["parallel"], r["n"]) for r in run["samples"]}
            == {(m, p, 60) for m in ("B1", "B3") for p in (1, 10, 30)}
        )
    with stack.psycopg.connect(stack.dsn("postgres")) as db:
        received = db.execute("""
            SELECT status,sent_count,tokens,elapsed_ms,validated,late FROM app.llm_reservation
            LEFT JOIN app.ops_delivery USING (assessment_id)
            WHERE purpose='EXPLAIN' AND model_version='gemini-3.5-flash-lite'
            ORDER BY sent_at
        """).fetchall()
        require(len(received) == restore["ops_delivery"] == restore["llm_reservation"])
        require(
            all(
                s == "SUCCESS" and count == 1 and valid and not late
                for s, count, _, _, valid, late in received
            )
        )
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
        "deployment_checks": stack.read("deployment-timing.json"),
        "https_runs": [*other, capacity],
        "https_probe": probe,
        "gemini_last_probe": gemini,
        "gemini_all_runs": {
            "calls": len(received),
            "tokens": sum(x[2] for x in received),
            "elapsed_ms": [x[3] for x in received],
        },
        "restore": restore,
        "rag": rag,
        "rag_replay": replay,
        "queue": {k: v for k, v in queue.items() if k != "at"},
        "incidents": incidents,
    }


if __name__ == "__main__":
    out = stack.HERE.parent / "p0-live-evidence.json"
    out.write_text(
        json.dumps(summarize(), ensure_ascii=False, indent=2) + "\n", encoding="utf8", newline="\n"
    )
