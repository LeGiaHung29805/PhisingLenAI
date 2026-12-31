"""Known cases only. Never open the new cohort during development."""

import argparse
import json
import runpy
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLDER = HERE.parent / "vn_scope7"
M = runpy.run_path(str(OLDER / "compare.py"))
Z = M["SEAL"]
A = runpy.run_path(str(HERE / "agent.py"))
load = M["load"]


def run(path=OLDER, route="hybrid", *, inspect=False):
    X = M["V4"]
    cases = load(path / "input.json")
    keys = load(path / "oracle.json")
    pairs = {}
    for o in keys:
        pairs.setdefault(o["family"], []).append(o)
    replies = {}
    reasons = Counter()
    details = {}
    texts = {}
    for row in cases:
        bot = A["Agent"](route)
        rid = row["id"]
        replies[rid] = []
        texts[rid] = row["turns"]
        for i, t in enumerate(row["turns"]):
            replies[rid].append(bot.step(t))
            reasons[bot.reason] += 1
            details[rid, i] = bot.reason
    metrics, hits, errors, _, required = M["score_one"](pairs, replies, X["helpers"]())
    summary = {
        "edits": M["revision_scores"](pairs, replies, errors, required),
        "data": path.name,
        "counts": metrics,
        "reasons": dict(reasons),
    }
    if path == OLDER:
        before = {(r["pair"], r["side"], r["turn"]): r["VN7"] for r in M["replay"]()}
        missed = []
        gained = []
        lost = []
        for key, group in pairs.items():
            ok = True
            for ab, row in zip("AB", group, strict=True):
                rid = row["id"]
                for i, g in enumerate(row["expected"]):
                    actual = replies[rid][i]
                    prev = before[key, ab, i + 1]
                    failures, advice = errors[rid][i]
                    if i == len(row["expected"]) - 1:
                        ok = ok and not prev["errors"]
                    if failures or advice:
                        missed.append(
                            {
                                "id": key + ab + "." + str(i + 1),
                                "topic": g["topic"],
                                "text": texts[rid][i],
                                "gold": g,
                                "pred": {k: actual[k] for k in g},
                                "reason": details[rid, i],
                                "new": not bool(prev["errors"]),
                                "kind": row["kind"],
                                "final": i + 1 == len(row["expected"]),
                            }
                        )
            if ok != hits[key]:
                (lost if ok else gained).append(key)
        summary.update(
            lost=lost,
            gained=gained,
            new_context_or_advice_failures=sum(r["new"] for r in missed),
        )
        if inspect:
            base = HERE.parents[2] / "artifacts/runs/vn71"
            base.mkdir(parents=True, exist_ok=True)
            (base / "known-misses.json").write_text(
                json.dumps(missed, ensure_ascii=False), encoding="utf8"
            )
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--inspect", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--verify", action="store_true")
    opts = parser.parse_args()
    summaries = []
    for p in (
        [OLDER]
        if opts.inspect
        else [
            OLDER,
            HERE.parent / "vn_scope6_1",
            HERE.parent / "vn_scope6",
            HERE.parent / "vn_scope5_1",
            M["V5"],
            HERE.parent / "vn_scope4",
        ]
    ):
        result = run(p, inspect=opts.inspect)
        summaries.append(result)
        print(
            p.name,
            {
                k: c[0]
                for k, c in result["counts"].items()
                if k
                in {
                    "both_final",
                    "both_full",
                    "joint_action",
                    "false_attribution",
                    "priority_pair",
                    "priority_false",
                    "overask",
                    "turn",
                    "action_RETRACT",
                    "kind/edit",
                    "stale_final",
                }
            },
            result.get("lost"),
        )
    path = HERE / "development.json"
    if opts.write:
        if opts.inspect:
            raise ValueError("all cohorts required")
        with path.open("x", encoding="utf8", newline="\n") as handle:
            handle.write(json.dumps(summaries, indent=2) + "\n")
    if opts.verify:
        M["check"](load(path) == summaries, "development drift")
