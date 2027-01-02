"""Offline passage benchmark and optional EV04 rerun. No product approval."""

import argparse
import json
import sys
from pathlib import Path

from eval.agents.v1_quality import contract, verify_sources
from eval.agents.v1_quality.__main__ import evaluate, offline

from . import grade, intent, search

CHALLENGE_PIN = "c6727c7a95dcd48249bb7d10cae8cf6a246a7117784b7b55f0cd3690d3b25d30"
SUITES = {
    "dev": ("queries.tsv", search.QUERIES_PIN),
    "challenge": ("challenge.tsv", CHALLENGE_PIN),
    "audit": ("audit.tsv", "ff47f8798237e414e65e44b69296fb3da6cf45998fa7208582480b90f13a1506"),
}


def run(submission=None, run_agent=False, suite="dev"):
    docs = search.corpus()
    filename, pin = SUITES[suite]
    questions = search.read_table(filename, pin, "id")
    if submission is None:
        predictions = {}
        for arm in search.ARMS:
            index = search.Ranking(docs, arm)
            predictions[arm] = {uid: index.predict(q) for uid, q in questions.items()}
        index = intent.IntentRanking(docs)
        predictions["intent"] = {uid: index.predict(q) for uid, q in questions.items()}
    else:
        predictions = {"submitted": contract.read(submission)}
    gold = grade.labels(questions, docs, suite)
    scores = {arm: grade.score(questions, docs, pred, gold) for arm, pred in predictions.items()}
    report = {
        "edition": f"rag001-{suite}-1",
        "release_authorized": False, "llm_calls": 0 if submission is None else None,
        "corpus": {"files_verified": 29, "sources_ranked": len({d.source for d in docs.values()}),
                   "passages": len(docs)},
        "pins": {"queries": pin,
                 "concepts": intent.CONCEPTS_PIN,
                 "intent": contract.hash_file(search.HERE / "intent.py"),
                 "judgments": grade.DATASETS[suite][1],
                 "grader": contract.hash_file(search.HERE / "grade.py"),
                 "ranker": (contract.hash_file(search.HERE / "search.py") if submission is None
                            else contract.hash_file(submission)),
                 "tokenizer": contract.hash_file(contract.ROOT / "src/phisinglenai/knowledge/hybrid.py"),
                 "passages": search.PASSAGES_PIN, "gzip_sums": verify_sources.SUMS_SHA256},
        "ranking": scores, "predictions": predictions,
    }
    if run_agent:
        reference = evaluate(verify_sources.ARCHIVE)
        report["ev04"] = {
            "slices": grade.diagnose(reference, contract.read(contract.HERE / "anchors.json")),
            "release": reference["sources"], "safety": reference["safety"],
            "benchmark": reference["benchmark"], "gates": reference["gates"],
        }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=SUITES, default="dev")
    parser.add_argument("--submission", type=Path, help="JSON mapping every query ID to 0..5 passage IDs")
    parser.add_argument("--agent", action="store_true", help="Also run the separate locked EV04 evaluator")
    parser.add_argument("--out", type=Path, help="Write the detailed JSON to a new file")
    parser.add_argument("--gate", action="store_true", help="Check the submitted or intent ranking")
    args = parser.parse_args()
    sys.addaudithook(offline)
    try:
        report = run(args.submission, args.agent, args.suite)
        if args.out:
            with args.out.open("x", encoding="utf8", newline="\n") as output:
                json.dump(report, output, sort_keys=True, indent=2, ensure_ascii=False)
                output.write("\n")
    except (OSError, ValueError, KeyError, EOFError) as error:
        sys.exit(f"RAG001 stopped: {error}")
    print(json.dumps({k: v["all"] for k, v in report["ranking"].items()}, indent=2))
    if args.agent:
        print(json.dumps(report["ev04"], indent=2))
    arm = "submitted" if args.submission else "intent"
    passed = all(report["ranking"][arm]["gates"].values())
    if args.agent:
        passed &= all(report["ev04"]["gates"].values())
    return 2 if args.gate and not passed else 0


if __name__ == "__main__":
    raise SystemExit(main())
