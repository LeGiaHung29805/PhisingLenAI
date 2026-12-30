"""Run from repository root with python -m eval.agents.v1_quality."""

import argparse
import json
import os
import sys
from pathlib import Path

from .contract import HERE, OVERLAY, candidate, hash_file, read, require, validate
from .measure import (
    aggregate_archive,
    aggregate_guided,
    compare,
    gates,
    predict_archive,
    predict_guided,
    rows_for,
    safeguards,
    test_matrix,
)


def offline(event, args):
    if event in {
        "socket.connect",
        "socket.sendto",
        "socket.getaddrinfo",
        "socket.gethostbyname",
        "subprocess.Popen",
        "os.system",
    }:
        raise RuntimeError("Offline evaluation blocked external I/O")


def evaluate(snapshots=None):
    inputs, gold, dialogs, expected, anchors = validate()
    digest = candidate()
    from phisinglenai import agents

    # CLI process only. Use the real overlay, without building or changing the app.
    agents.__path__.append(str(OVERLAY))
    from phisinglenai.agents import guided, local_input
    from phisinglenai.agents.vn_scope81.evidence import Index

    require(
        all(
            Path(m.__file__).resolve().parent == OVERLAY for m in (guided, local_input)
        ),
        "Wrong overlay import",
    )
    index = Index(snapshots, snapshots) if snapshots else Index()
    sources = None
    if snapshots:
        from phisinglenai.agents.reference_review import review

        # In-memory, synthetic context rows. The file checks are real. No DB is queried.
        corpus = [
            row
            for topic, slots in guided.SLOTS.items()
            for i, codes in enumerate(slots)
            for c in codes
            for row in rows_for(guided, topic, {i: c})
        ]
        dossier = review(snapshots, corpus)
        steps = [s for item in dossier["items"] for s in item["steps"]]
        sources = {
            "state": dossier["state"],
            "files": dossier["verified_files"],
            "steps": len(steps),
            "draft": sum(s["level"] == "DIRECT_DRAFT" for s in steps),
        }
        require(
            sources == {"state": "REVIEW_ONLY", "files": 29, "steps": 24, "draft": 24},
            "Unexpected source edition",
        )
    full = predict_archive(inputs, index)
    guided_predictions = predict_guided(dialogs, guided, local_input)
    metrics, cards = aggregate_archive(full, gold, anchors if snapshots else None)
    ui, checks = aggregate_guided(dialogs, guided_predictions, expected)
    report = {
        "benchmark": hash_file(HERE / "benchmark.lock.json"),
        "candidate": digest,
        "sources": sources,
        "llm_calls": 0,
        "archive": metrics,
        "guided": ui,
        "matrix": test_matrix(guided),
        "safety": safeguards(guided, local_input, index, bool(snapshots)),
        "cases": {"archive": cards, "guided": checks},
    }
    report["gates"] = gates(report)
    require(candidate() == digest, "Candidate changed during run")
    return report


def errors(report):
    lines = ["case,topic,branch,voice,stage,failed_checks"]
    for k, r in report["cases"]["archive"].items():
        m = r["marks"][-1]
        if not m["joint"]:
            lines.append(
                ",".join(
                    [
                        k,
                        r["topic"],
                        r["branch"],
                        r["voice"],
                        r["stage_hint"],
                        "|".join(m["flags"]),
                    ]
                )
            )
    return "\n".join(lines) + "\n"


def guided_errors(report):
    lines = [
        "case,turn,topic,expected_delta,proposal,expected_next,actual_next,repeated"
    ]
    for k, record in sorted(report["cases"]["guided"].items()):
        for pos, mark in enumerate(record["marks"], 1):
            if mark["correct"]:
                continue
            cells = [
                k,
                str(pos),
                record["topic"],
                "|".join(mark["expected_delta"]) or "NONE",
                "|".join(mark["proposal"]) or "NONE",
                (mark["expected_plan"] or {}).get("question", "NONE"),
                (mark["plan"] or {}).get("question", "NONE"),
                str(mark["repeat"]),
            ]
            lines.append(
                ",".join(("DROP_" + c[1:]) if c.startswith("-") else c for c in cells)
            )
    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--snapshots", type=Path)
    p.add_argument(
        "--compare", type=Path, help="prior result.json for the same locked inputs"
    )
    p.add_argument("--gate", action="store_true")
    args = p.parse_args()
    if args.out.exists() and (not args.out.is_dir() or any(args.out.iterdir())):
        p.error("Choose a new or empty output folder. Existing evidence is immutable.")
    if args.snapshots and not args.snapshots.is_dir():
        p.error("Snapshot directory missing")
    for key in list(os.environ):
        if key.startswith(
            ("GEMINI", "GOOGLE_API", "OPENAI", "DATABASE_URL", "PG", "OIDC", "PLA_")
        ):
            os.environ.pop(key, None)
    sys.addaudithook(offline)
    data = evaluate(args.snapshots)
    if args.compare:
        delta = compare(read(args.compare), data)
        data["comparison"] = delta
        data["gates"]["no_regressions"] = not (
            delta["losses"] or delta["final_regressions"] or delta["guided_regressions"]
        )
    args.out.mkdir(parents=True, exist_ok=True)
    serialized = (
        json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        + "\n"
    )
    summary = {k: v for k, v in data.items() if k != "cases"}
    for name, text in [
        ("result.json", serialized),
        ("errors.csv", errors(data)),
        ("guided-errors.csv", guided_errors(data)),
        (
            "summary.json",
            json.dumps(summary, sort_keys=True, ensure_ascii=False, indent=2) + "\n",
        ),
    ]:
        with (args.out / name).open("x", encoding="utf8", newline="\n") as f:
            f.write(text)
    failed = [k for k, v in data["gates"].items() if not v]
    print(
        json.dumps(
            {
                "archive": data["archive"]["slices"]["all"],
                "families": data["archive"]["complete_families"],
                "guided": data["guided"]["slices"]["all"],
                "matrix": data["matrix"],
                "safety": data["safety"],
                "rag": data["archive"]["retrieval"],
                "failed": failed,
                "calls": data["llm_calls"],
            },
            ensure_ascii=False,
        )
    )
    return 2 if args.gate and failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
