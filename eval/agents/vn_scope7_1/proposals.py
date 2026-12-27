"""Post-eval playback of suggestions across a *separate* owner approval boundary.

Two scripted owners form reference points, not estimates of user behavior.
Predictions stay frozen. The owner may refuse a suggestion, never add a fact.
An omitted fact in an ANSWER cannot be interpreted as a request to erase it.
"""

import argparse
import json
import runpy
from collections import Counter
from itertools import groupby
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = runpy.run_path(str(HERE / "compare.py"))
SCHEMA = runpy.run_path(str(HERE / "agent.py"))["schema"]
TARGET = HERE / "proposal-impact.json"
POLICIES = ("accept_all", "verify_each")
check = M["check"]


def fields(topic, codes):
    result = {(topic, SCHEMA[topic][c]): c for c in codes}
    check(len(result) == len(codes), "ambiguous proposal")
    return result


def suggest(state, topic, mode, codes):
    """Only the current projection and the three public prediction fields."""
    if mode in {"CLARIFY", "OTHER"}:
        check(not codes, "unexpected facts")
        return []
    check(topic in SCHEMA and mode in ("ANSWER", "RETRACT"), "unsupported reply")
    candidates = fields(topic, codes)
    if mode == "ANSWER":
        return [
            (key, code, False)
            for key, code in sorted(candidates.items())
            if state.get(key) != code
        ]
    previous = {key: value for key, value in state.items() if key[0] == topic}
    removed = previous.keys() - candidates.keys()
    if len(removed) != 1 or not candidates.items() <= previous.items():
        return []
    key = next(iter(removed))
    return [(key, previous[key], True)]


def scenario(dialog, version, policy):
    check(policy in POLICIES, "unknown policy")
    state, truth = {}, {}
    stats = Counter(dialogues=1)
    plan = []
    before = {}
    for i, row in enumerate(dialog, 1):
        if i == len(dialog) - 1:
            before = dict(state)
        out = row[version]
        offers = suggest(state, out["topic"], out["mode"], out["facts"])
        # The separate owner and scorer can see the synthetic truth only after
        # the complete list of candidate changes has been proposed.
        gold = row["gold"]
        mode = gold["mode"]
        if mode in ("ANSWER", "RETRACT"):
            truth = fields(gold["topic"], gold["facts"])
        changes = []
        for key, code, retract in offers:
            valid = (
                (mode == "RETRACT" and key[0] == gold["topic"] and key not in truth)
                if retract
                else (mode == "ANSWER" and truth.get(key) == code)
            )
            approved = valid or policy == "accept_all"
            old = state.get(key)
            if retract:
                check(old == code, "unsafe erase")
            else:
                check(old != code, "redundant mutation")
            stats["proposals"] += 1
            stats["invalid_suggestions"] += int(not valid)
            stats["declined"] += int(not approved)
            if approved:
                stats["confirmations"] += 1
                stats["invalid_confirmations"] += int(not valid)
                stats["retract" if retract else "replace" if old else "set"] += 1
                if retract:
                    del state[key]
                else:
                    state[key] = code
            changes.append((key[0], code, retract, old, approved))
        plan.append((changes, dict(state)))
        stats["turns"] += 1
        stats["matching_turns"] += int(state == truth)
        stats["multi_suggestion_turns"] += int(len(offers) > 1)
        if i == len(dialog) - 1:
            stats["after_change_match"] += int(state == truth)
            stats["withdraw_match" if mode == "RETRACT" else "edit_match"] += int(
                state == truth
            )
    stats["all_turns_match"] += int(stats["matching_turns"] == len(dialog))
    stats["final_match"] += int(state == truth)
    stats["final_carries_obsolete_prechange_value"] += int(
        any(
            value == state.get(key) and truth.get(key) != value
            for key, value in before.items()
        )
    )
    stats["final_missing"] += int(bool(truth.keys() - state.keys()))
    stats["final_wrong_or_extra"] += int(bool(state.items() - truth.items()))
    if policy == "verify_each":
        check(stats["invalid_confirmations"] == 0, "owner accepted an invalid offer")
    return stats, plan


def dialogs():
    for name in ("freeze.json", "data.lock.json"):
        M["SEAL"]["verify"](name)
    data = []
    for _, group in groupby(M["replay"](), key=lambda x: (x["pair"], x["side"])):
        dialogue = list(group)
        check(
            [r["turn"] for r in dialogue] == list(range(1, len(dialogue) + 1)),
            "missing turn",
        )
        data.append(dialogue)
    check(len(data) == 480 and sum(map(len, data)) == 2310, "wrong cohort")
    return data


def report():
    data = dialogs()
    metrics = {}
    for version in M["MODELS"]:
        metrics[version] = {}
        for policy in POLICIES:
            scores = {
                topic: Counter() for topic in ("ALL", "INVEST", "JOB", "RECOVERY")
            }
            for dialogue in data:
                stats, _ = scenario(dialogue, version, policy)
                for name in ("ALL", dialogue[-1]["gold"]["topic"]):
                    scores[name].update(stats)
            for part in scores.values():
                check(
                    part["proposals"] == part["declined"] + part["confirmations"],
                    "proposal accounting",
                )
                check(
                    part["confirmations"]
                    == sum(part[k] for k in ("set", "replace", "retract")),
                    "write accounting",
                )
            metrics[version][policy] = scores
    return {
        "scope": "POST_HOC_SIMULATED_OWNER",
        "db_checked_separately_for": "VN71",
        "prediction_feedback": False,
        "metrics": metrics,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    summary = report()
    if args.write:
        with TARGET.open("x", encoding="utf8", newline="\n") as stream:
            stream.write(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    check(M["load"](TARGET) == summary, "proposal impact drift")
    for version, owners in summary["metrics"].items():
        for owner, counts in owners.items():
            print(version, owner, counts["ALL"]["final_match"], "/ 480")
