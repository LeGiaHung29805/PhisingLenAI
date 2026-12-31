"""Post-hoc audit of required action text against the quarantined VN5 sources.

The runner cannot publish. The original locator metric, candidate and evaluation
are untouched. Verification of HTML bytes is an explicit additional local check.
"""

import argparse
import json
import runpy
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = runpy.run_path(str(HERE / "compare.py"))
E = runpy.run_path(str(M["V5"] / "evidence.py"))
check, load = M["check"], M["load"]
REPORT = HERE / "evidence-coverage.json"


def bindings(raw=False, revoked=()):
    review = E["Review"](raw=raw)
    cards = load(E["KB"] / "dialogue-kb.json")["groups"]
    if revoked and not raw:
        raise ValueError("revocation simulation requires verified bytes")
    for sid in revoked:
        check(sid in review.ids, "unknown source")
        review.revoke(sid)
    claims = defaultdict(dict)
    for (topic, code, step), claim in review.claims.items():
        claims[topic, code][step] = claim["level"]
    result = {}
    for (topic, code), levels in claims.items():
        action = cards[topic]["states"][code]["action"]
        if raw:
            opts = {"reviewer": True, "current": True}
            proposal = review.lookup(topic, code, action, **opts)
            verified = review.confirm(proposal, topic, code, action, **opts)
            check(
                verified["status"] == "REVIEW_ONLY" and not verified["publishable"],
                "rights",
            )
            live = {step["step"]: step["level"] for step in verified["steps"]}
            check(
                live.keys() == levels.keys() and (bool(revoked) or live == levels),
                "scope",
            )
            levels = live
        result[topic, code] = action, levels
    return result


def match(row, name, actions):
    """The actual displayed action must exactly include each bound phrase."""
    p = row[name]
    return not any(
        p[k] for k in ("errors", "advice_errors", "obligation_errors")
    ) and all(action in p["reply"] for action in actions)


def audit(raw=False, revoked=()):
    M["SEAL"]["verify"]("freeze.json")
    M["SEAL"]["verify"]("data.lock.json")
    bound = bindings(raw, revoked)
    totals = {name: defaultdict(Counter) for name in M["MODELS"]}
    unmet = {name: Counter() for name in M["MODELS"]}
    for row in M["replay"]():
        gold = row["gold"]
        topic = gold["topic"]
        if topic not in M["TOPICS"] or gold["mode"] not in ("ANSWER", "RETRACT"):
            continue
        facts = gold["facts"]
        check(facts and len(facts) == len(set(facts)), "unscoped action")
        actions = [bound[topic, code][0] for code in facts]
        levels = {
            code + "/" + key: val
            for code in facts
            for key, val in bound[topic, code][1].items()
        }
        check(bool(levels), "unbound action")
        kind = (
            "gap"
            if "GAP" in levels.values()
            else "context"
            if "CONTEXT" in levels.values()
            else "direct_draft"
        )
        for name, by_topic in totals.items():
            passed = match(row, name, actions)
            for group in ("ALL", topic):
                tally = by_topic[group]
                tally["required"] += 1
                tally["potential_" + kind] += 1
                tally["matched"] += int(passed)
                tally["matched_" + kind] += int(passed)
                tally["publishable"] += 0
            if passed:
                unmet[name].update(k for k, v in levels.items() if v != "DIRECT_DRAFT")
    result = {"policy": "QUARANTINE", "counts": totals, "not_direct_in_matched": unmet}
    metrics = load(HERE / "results.json")["metrics"]
    for name, by_topic in totals.items():
        tally = by_topic["ALL"]
        check(
            [tally["matched"], tally["required"]]
            == metrics[name]["joint_context_action"],
            "text drift",
        )
        check(
            sum(tally["matched_" + k] for k in ("gap", "context", "direct_draft"))
            == tally["matched"],
            "partition",
        )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.write and not args.raw:
        parser.error("--write requires verified local HTML via --raw")
    obj = audit(args.raw)
    if args.write:
        with REPORT.open("x", encoding="utf8", newline="\n") as target:
            target.write(json.dumps(obj, indent=2, sort_keys=True) + "\n")
    check(obj == load(REPORT), "coverage drift")
    print("raw_verified", args.raw, "publishable", 0)
    for version, summaries in obj["counts"].items():
        print(version, dict(summaries["ALL"]))
