"""Post-run diagnostics by length, role, event edits and priority. No new inference."""

import argparse
import json
import runpy
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
C = runpy.run_path(str(HERE / "compare.py"))
SUMMARY = HERE / "slices.json"


def failure(r):
    return bool(r["errors"] or r["advice_errors"] or r["obligation_errors"])


def audit():
    for lock in ("freeze.json", "data.lock.json"):
        C["SEAL"]["verify"](lock)
    group = defaultdict(lambda: defaultdict(list))
    for row in C["replay"]():
        group[row["pair"]][row["side"]].append(row)
    metrics = C["load"](HERE / "results.json")["metrics"]
    totals = {}
    for model in C["MODELS"]:
        counts = defaultdict(lambda: [0, 0])
        failed = []
        attributions = []

        def add(name, yes, counts=counts):
            counts[name][0] += int(yes)
            counts[name][1] += 1

        for key, branches in group.items():
            a, b = branches["A"], branches["B"]
            focus = a[0]["gold"]["topic"] in C["TOPICS"]
            n = len(a)
            assert n == len(b)
            passed = all(not branch[-1][model]["errors"] for branch in (a, b))
            full = all(not failure(r[model]) for branch in (a, b) for r in branch)
            attrs = ["overall", "length/" + str(n), "long" if n >= 5 else "short"]
            if focus:
                attrs.extend(
                    (
                        "priority",
                        "priority/" + a[0]["style"],
                        "priority/" + a[0]["kind"],
                    )
                )
                if n >= 5:
                    attrs.append("priority_long")
            if any(r["gold"]["mode"] == "RETRACT" for r in a[:-2]):
                attrs.append("withdraw_before_intervention")
            for k in attrs:
                add(k, passed)
                add(k + "/strict", full)
            if not passed:
                failed.append(key)
            for side, history in branches.items():
                anchor = history[-2]
                if anchor["gold"]["mode"] == "OTHER":
                    add(
                        "other_then_correct",
                        not failure(anchor[model]) and not failure(history[-1][model]),
                    )
                if anchor["gold"]["mode"] == "CLARIFY":
                    add(
                        "unsure_then_correct",
                        not failure(anchor[model]) and not failure(history[-1][model]),
                    )
                for r in history:
                    p = r[model]
                    g = r["gold"]
                    if g["mode"] in {"OTHER", "CLARIFY"} and (
                        p["facts"] or p["mode"] in {"ANSWER", "RETRACT"}
                    ):
                        attributions.append(f"{key}{side}.{r['turn']}")
                    if focus and g["mode"] in {"ANSWER", "RETRACT"}:
                        add("priority_joint", not failure(p))
                        if r is history[-1]:
                            add("priority_final_action", not failure(p))
                        if r is anchor:
                            add("priority_changed_action", not failure(p))
        for code, metric in (
            ("overall", "both_final"),
            ("priority", "priority_pair"),
            ("priority_joint", "joint_action"),
        ):
            if counts[code] != metrics[model][metric]:
                raise ValueError(code + " changed")
        if len(attributions) != metrics[model]["false_attribution"][0]:
            raise ValueError("attribution drift")
        totals[model] = {
            "counts": dict(sorted(counts.items())),
            "failed_pairs": sorted(failed),
            "attribution": sorted(attributions),
        }
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    report = audit()
    if args.write:
        with SUMMARY.open("x", encoding="utf8", newline="\n") as stream:
            stream.write(json.dumps(report, indent=2) + "\n")
    if C["load"](SUMMARY) != report:
        raise ValueError("slice drift")
    for tag, r in report.items():
        print(tag, len(r["failed_pairs"]), "pairs to inspect")
