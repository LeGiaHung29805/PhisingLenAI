"""Post-run descriptive breakdown. This is separate from the locked endpoint."""

import json
import runpy
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
m = runpy.run_path(str(HERE / "compare.py"))
priority = m["TOPICS"]
load = m["load"]


def audit(rows=None, models=("VN4", "VN5"), directory=HERE):
    if rows is None:
        rows = map(json.loads, m["read"](directory / "replay.jsonl").splitlines())
    groups = defaultdict(list)
    for row in rows:
        groups[row["pair"], row["side"]].append(row)
    gold = load(directory / "oracle.json")
    meta = {row["family"]: row for row in gold}
    index = {
        (r["topic"], r["code"])
        for r in load(HERE.parent / "vn_scope3/sources.json")["records"]
        if r["scope"] == "ACTION_CANDIDATE"
    }
    report = {}
    for name in models:
        labels = defaultdict(lambda: [0, 0])
        issues = Counter()
        attribution = []
        obligations = Counter()
        fail = defaultdict(list)
        examples = []
        first = Counter()
        root_turns = defaultdict(list)
        attribution_texts = set()
        channel = Counter()

        def add(k, passed, labels=labels):
            labels[k][0] += int(passed)
            labels[k][1] += 1

        for (pair, side), history in groups.items():
            topic = meta[pair]["group"]
            focus = topic in priority
            if history[-1][name]["errors"]:
                initial = next(t for t in history if t[name]["errors"])
                phase = (
                    "opening"
                    if initial["turn"] == 1
                    else "final"
                    if initial == history[-1]
                    else "intervention"
                    if initial == history[-2]
                    else "prefix"
                )
                first[phase] += 1
                root_turns[phase].append(f"{pair}{side}.{initial['turn']}")
                if focus:
                    first["priority_" + phase] += 1
            for r in history:
                gold = r["gold"]
                p = r[name]
                rid = f"{pair}{side}.{r['turn']}"
                if gold["mode"] in {"OTHER", "CLARIFY"} and (
                    p["facts"] or p["mode"] in {"ANSWER", "RETRACT"}
                ):
                    attribution.append(rid)
                    attribution_texts.add(r["text"])
                    channel[gold["mode"]] += 1
                for code in p["facts"]:
                    if (p["topic"], code) in index:
                        add(
                            "candidate_right",
                            p["topic"] == topic and code in gold["facts"],
                        )
                        add("candidate_action_pass", not p["advice_errors"])
                if not focus:
                    continue
                if gold["mode"] in {"ANSWER", "RETRACT"}:
                    passed = not p["advice_errors"] and not p["obligation_errors"]
                    add("priority_" + gold["mode"], passed)
                    add(topic + "_" + gold["mode"], passed)
                    if not passed:
                        if p["mode"] in {"CLARIFY", "OTHER", "BLOCK"}:
                            issues["abstain"] += 1
                        elif p["mode"] != gold["mode"]:
                            issues["wrong_mode"] += 1
                        elif set(p["facts"]) - set(gold["facts"]):
                            issues["extra_or_replaced"] += 1
                        elif set(gold["facts"]) - set(p["facts"]):
                            issues["missing"] += 1
                        else:
                            issues["text_only"] += 1
                    obligations.update(p["obligation_errors"])
                    for code in gold["facts"]:
                        # A partial per-code check never substitutes for the full reply.
                        satisfied = not any(
                            err.startswith("missing:" + code + ":")
                            for err in p["obligation_errors"]
                        )
                        add("required/" + code, satisfied)
                        if not satisfied:
                            fail[code].append(rid)
            if side != "A":
                continue
            final = history[-1][name], groups[pair, "B"][-1][name]
            ok = all(not r["errors"] for r in final)
            if focus:
                add("focus_" + meta[pair]["kind"], ok)
                add("focus_" + meta[pair]["style"], ok)
                add("focus_opening_topic", history[0][name]["topic"] == topic)
                add("focus_opening", not history[0][name]["errors"])
                if not ok:
                    examples.append(pair)
        report[name] = {
            "first_error_in_failed_dialogues": dict(first),
            "first_error_ids": dict(root_turns),
            "wrong_attribution_by_mode": dict(channel),
            "unique_attribution_texts": len(attribution_texts),
            "metrics": dict(sorted(labels.items())),
            "wrong_attribution": attribution,
            "primary_action_failures": dict(issues),
            "specific_errors": dict(sorted(obligations.items())),
            "failed_priority_pairs": sorted(examples),
            "missing_obligations": dict(sorted(fail.items())),
        }
    return report


if __name__ == "__main__":
    out = audit()
    target = HERE / "breakdown.json"
    if sys.argv[1:] == ["--write"]:
        with target.open("x", encoding="utf8", newline="\n") as dest:
            dest.write(json.dumps(out, indent=2) + "\n")
    else:
        m["check"](out == load(target), "breakdown drift")
    print("Two versions audited.")
