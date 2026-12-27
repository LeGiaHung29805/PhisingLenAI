"""Post-run stress test: revoke a single article or every quarantined source.

Run with --raw to check all bytes locally. The default checks the recorded
impact using the manifest and replay only, without making publication claims.
"""

import argparse
import json
import runpy
from collections import Counter
from copy import deepcopy
from pathlib import Path

HERE = Path(__file__).resolve().parent
C = runpy.run_path(str(HERE / "evidence_coverage.py"))
M, E = C["M"], C["E"]
load, check = M["load"], M["check"]
TARGET = HERE / "revocation.json"


def check_source(review, actions, withdraw):
    copy = deepcopy(review)
    auth = {"reviewer": True, "current": True}
    before = {
        key: copy.lookup(*key, action, **auth) for key, (action, _) in actions.items()
    }
    for src in withdraw:
        copy.revoke(src)
        copy.revoke(src)
    check(copy.epoch == len(withdraw), "duplicate revocation")
    updated = {}
    for key, (action, _) in actions.items():
        proposed = before[key]
        check(
            proposed["status"] == "REVIEW_ONLY" and not proposed["publishable"],
            "unexpected publishing",
        )
        stale = copy.confirm(proposed, *key, action, **auth)
        check(
            stale == {"status": "ABSTAIN", "publishable": False}, "stale result reused"
        )
        fresh = copy.lookup(*key, action, **auth)
        checked = copy.confirm(fresh, *key, action, **auth)
        check(
            checked["status"] == "REVIEW_ONLY" and not checked["publishable"],
            "publish bypass",
        )
        for step in checked["steps"]:
            check(
                not any(loc["source"] in withdraw for loc in step["locators"]),
                "revoked locator",
            )
            check(
                (step["level"] == "GAP") == (not step["locators"]),
                "invalid evidence level",
            )
            updated[key, step["step"]] = step["level"]
        for options in (
            {"current": False, "reviewer": True},
            {"current": True, "reviewer": False},
        ):
            check(
                copy.confirm(fresh, *key, action, **options)["status"] == "ABSTAIN",
                "revoked access",
            )
    return updated


def audit(raw=False):
    for name in ("freeze.json", "data.lock.json"):
        M["SEAL"]["verify"](name)
    review = E["Review"](raw=raw)
    actions = C["bindings"]()
    cases = Counter()
    for row in M["replay"]():
        g = row["gold"]
        if g["mode"] not in ("ANSWER", "RETRACT"):
            continue
        ids = tuple((g["topic"], code) for code in sorted(g["facts"]))
        if C["match"](row, "VN71", [actions[k][0] for k in ids]):
            cases[ids] += 1
    baseline = load(HERE / "evidence-coverage.json")["counts"]["VN71"]["ALL"]
    check(sum(cases.values()) == baseline["matched"], "wrong matched population")
    reference = {
        ((topic, code), step): item
        for (topic, code, step), item in review.claims.items()
    }
    scenarios = {}
    for name, withdraw in [(sid, {sid}) for sid in sorted(review.ids)] + [
        ("ALL", set(review.ids))
    ]:
        levels = {
            key: (
                r["level"]
                if r["locators"] and r["locators"][0]["source"] not in withdraw
                else "GAP"
            )
            for key, r in reference.items()
        }
        if raw:
            check(
                levels == check_source(review, actions, withdraw),
                "withdrawal semantics drift",
            )
        changes = sorted(
            "/".join((*k, step))
            for (k, step), value in levels.items()
            if value != reference[k, step]["level"]
        )
        counts = Counter()
        for keys, n in cases.items():
            labels = {level for (key, _), level in levels.items() if key in keys}
            check(bool(labels), "missing action bindings")
            level = (
                "gap"
                if "GAP" in labels
                else "context"
                if "CONTEXT" in labels
                else "direct_draft"
            )
            counts[level] += n
        scenarios[name] = {
            "new_gaps": changes,
            "matched_gap": counts["gap"],
            "matched_context": counts["context"],
            "matched_direct_draft": counts["direct_draft"],
            "additional_gap_turns": counts["gap"] - baseline["matched_gap"],
            "lost_direct_draft_turns": baseline["matched_direct_draft"]
            - counts["direct_draft"],
        }
    check(
        scenarios["ALL"]["matched_gap"] == baseline["matched"], "incomplete withdrawal"
    )
    return {
        "policy": "QUARANTINE",
        "turns": baseline["matched"],
        "actions": len(actions),
        "sources": len(review.ids),
        "scenarios": scenarios,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--raw", action="store_true")
    args = parser.parse_args()
    if args.write and not args.raw:
        parser.error("record only after local byte verification")
    result = audit(raw=args.raw)
    if args.write:
        with TARGET.open("x", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(result, indent=2) + "\n")
    check(load(TARGET) == result, "revocation impact drift")
    print(
        "raw_verified",
        args.raw,
        "scenarios",
        len(result["scenarios"]),
        "actions",
        result["actions"],
        "publishable",
        0,
    )
