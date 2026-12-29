"""Post-hoc limits for the pinned corpus with perfect extraction. No new claims or fetches."""

import argparse
import json
from collections import Counter
from pathlib import Path

from rubric import CHECKS
from run import BASE, check_lock, read
from score import check, displays, evidence, unpack


def audit(ref):
    check_lock()
    labels = read("labels.json")
    oracle, proofs, _ = evidence(ref)
    stats = read("metrics.json")
    ceilings = Counter()
    max_by_branch = Counter()
    eligible = Counter()
    demand = Counter()
    for y in labels.values():
        required = [(y["topic"], code, step) for code in y["facts"] for step in CHECKS[code]]
        demand.update(required)
        levels = [oracle[key]["level"] for key in required]
        ceilings.update(levels)
        if set(levels) == {"DIRECT_DRAFT"}:
            max_by_branch[y["branch"]] += 1
            eligible[y["topic"]] += 1
    result = {
        "required": sum(ceilings.values()),
        "supply": dict(ceilings),
        "strict_max": sum(max_by_branch.values()),
        "by_topic": dict(eligible),
        "by_branch": {k: max_by_branch[k] for k in ("edit", "withdraw")},
    }
    for arm in ("local", "selective"):
        mismatches = Counter()
        supported = Counter()
        for uid, sample in unpack(arm).items():
            y = labels[uid]
            reply = sample["outputs"][-1]
            for row in reply["review"]:
                if "locator" not in row:
                    continue
                code = row["code"]
                topic = reply["topic"]
                key = (topic, code, row["step"])
                origin = oracle[key]
                loc = row["locator"]
                if not (
                    origin["locators"][0] == loc
                    and row["payload"] == proofs[loc["source"]]
                    and row["action_sha256"] == origin["action_sha256"]
                    and row["level"] == origin["level"]
                    and displays(reply["reply"], origin["action_sha256"])
                ):
                    mismatches["binding"] += 1
                elif topic != y["topic"] or code not in y["facts"]:
                    mismatches["state"] += 1
                else:
                    supported[key] += 1
        reported = stats["overall"][arm]["rag_final"]
        check(
            sum(mismatches.values()) == reported["wrong_source"]
            and sum(supported.values()) == reported["correct_source"],
            "evidence mismatch",
        )
        result[arm] = {
            "wrong_reference": dict(mismatches),
            "steps": [
                {
                    "topic": topic,
                    "code": code,
                    "step": step,
                    "level": oracle[topic, code, step]["level"],
                    "required": n,
                    "matched": supported[topic, code, step],
                }
                for (topic, code, step), n in sorted(demand.items())
            ],
        }
    check(result["required"] == stats["overall"]["selective"]["rag_final"]["required"], "denominator")
    (BASE / "coverage.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf8",
        newline="\n",
    )
    print({k: v for k, v in result.items() if k not in ("selective", "local")})
    for name in ("local", "selective"):
        print(name, result[name]["wrong_reference"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ref", type=Path, required=True)
    audit(parser.parse_args().ref)
