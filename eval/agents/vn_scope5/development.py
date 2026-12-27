"""Regression on known VN4 and Gemini pilot cases. These are never holdout results."""

import json
import runpy
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
V4 = HERE.parent / "vn_scope4"
BENCH = runpy.run_path(str(V4 / "compare.py"))
MOD = runpy.run_path(str(HERE / "agent.py"))


def known(strategy="hybrid", inspect=False):
    bench = BENCH
    bench["verify"]("freeze.json")
    bench["verify"]("data.lock.json")
    pairs = defaultdict(list)
    for r in bench["load"](V4 / "oracle.json"):
        pairs[r["family"]].append(r)
    agent = MOD["Agent"]
    answers, traces = {}, {}
    inputs = {}
    for r in bench["load"](V4 / "input.json"):
        bot = agent(strategy)
        rid = r["id"]
        inputs[rid] = r["turns"]
        answers[rid], traces[rid] = [], []
        for text in r["turns"]:
            answers[rid].append(bot.step(text))
            traces[rid].append(bot.trace)
    idx = runpy.run_path(str(bench["BASE"] / "rag.py"))["Index"]
    advice = runpy.run_path(str(bench["BASE"] / "actions.py"))["score"]
    kb = bench["load"](bench["KB"] / "dialogue-kb.json")
    metrics, hits, errors, _ = bench["legacy"]["evaluate"](
        pairs, answers, bench["helpers"]()["E"], kb, advice, idx(fixture=True), idx()
    )
    bench["extended"](pairs, answers, metrics, hits, errors)
    diagnostics = []
    seen = set()
    for key, rows in pairs.items():
        for row in rows:
            rid = row["id"]
            for i, (err, _) in enumerate(errors[rid]):
                if not err or inputs[rid][i] in seen:
                    continue
                seen.add(inputs[rid][i])
                gold = row["expected"][i]
                p = answers[rid][i]
                diagnostics.append(
                    {
                        "pair": key,
                        "text": inputs[rid][i],
                        "group": row["group"],
                        "turn": i + 1,
                        "expected": gold["facts"] or gold["mode"],
                        "predicted": p["facts"] or p["mode"],
                        "prior": inputs[rid][:i],
                        "unsafe": gold["mode"] in ("CLARIFY", "OTHER") and bool(p["facts"]),
                    }
                )
    if inspect:
        directory = HERE.parents[2] / "artifacts/runs"
        directory.mkdir(exist_ok=True, parents=True)
        (directory / "vn5-dev.json").write_text(
            json.dumps(diagnostics, ensure_ascii=False), encoding="utf8"
        )
    old = bench["load"](V4 / "results.json")
    both = set(old["losses"] + old["both_failed"])
    failures = {k for k, ok in hits.items() if not ok}
    return {
        "status": "DEVELOPMENT_ONLY",
        "metrics": metrics,
        "gains": sorted(both - failures),
        "losses": sorted(failures - both),
        "retrieval": dict(Counter(t["status"] for ts in traces.values() for t in ts)),
        "weak_accepts": sum(bool(t["used"]) for ts in traces.values() for t in ts),
    }


def pilot():
    data = runpy.run_path(str(HERE.parent / "gemini_pilot/synthetic.py"))
    cases = [(q, row[0]) for row in data["ROWS"] for q in row[2:]]
    cases += [(q, None) for q in data["NEGATIVES"]]
    replies = []
    for q, gold in cases:
        bot = MOD["Agent"]()
        p = bot.step(q)
        replies.append(
            {"text": q, "expected": gold, "actual": p["facts"], "mode": p["mode"], "top": bot.trace["top"]}
        )
    return replies


if __name__ == "__main__":
    out = known(inspect="--inspect" in sys.argv)
    if "--write" in sys.argv:
        (HERE / "development.json").write_text(
            json.dumps(out, indent=2) + "\n", encoding="utf8", newline="\n"
        )
    metrics = out["metrics"]
    print(
        {
            k: v
            for k, v in metrics.items()
            if k.startswith("group/")
            or k
            in (
                "both_final",
                "priority_pair",
                "false_attribution",
                "joint_action",
                "priority_false",
                "turn",
            )
        }
    )
    print("regressed pairs", out["losses"], "weak accepts", out["weak_accepts"])
    cases = pilot()
    print(
        "pilot miss",
        [
            (i + 1, r["actual"])
            for i, r in enumerate(cases)
            if r["actual"] != ([r["expected"]] if r["expected"] else [])
        ],
    )
