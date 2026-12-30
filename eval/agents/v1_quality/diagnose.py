"""Post-run ablations. Never modify the preregistered dashboard or its gates."""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from .__main__ import offline
from .contract import HERE, OVERLAY, SRC, candidate, hash_file, read, require, validate
from .measure import aggregate_guided, predict_guided, test_matrix


def pinned_edits(inputs, gold, guided, local_input):
    """Present only the correction with confirmed old/kept facts, per previous V1 study."""
    dialogs, labels = {}, {}
    for row in inputs:
        key = row["id"]
        y = gold[key]
        dialogs[key] = {
            "topic": y["topic"],
            "confirmed": [y["old"], y["keep"]],
            "turns": [{"message": row["turns"][-2], "accept": True}],
        }
        change = (
            "-" + y["old"]
            if y["branch"] == "withdraw"
            else next(c for c in y["facts"] if c != y["keep"])
        )
        labels[key] = {"voice": y["style"], "focus": y["branch"], "deltas": [[change]]}
    results = predict_guided(dialogs, guided, local_input)
    stats, _ = aggregate_guided(dialogs, results, labels)
    return {k: v for k, v in stats["slices"].items() if not k.startswith("voice.")}


def with_known_changes(dialogs, goals, predictions, guided):
    """Replace text interpretation alone by the expected delta. Retain the real selector."""
    from .contract import transition
    from .measure import plan_summary, rows_for

    with_gold = {}
    for key, row in dialogs.items():
        topic = row["topic"]
        state = transition(topic, {}, row["confirmed"])
        with_gold[key] = []
        for turn, delta in zip(row["turns"], goals[key]["deltas"], strict=True):
            if turn["accept"]:
                state = transition(topic, state, delta)
            choice = guided.select(rows_for(guided, topic, state))
            with_gold[key].append({"proposal": delta, "plan": plan_summary(choice)})
    stats, _ = aggregate_guided(dialogs, with_gold, goals)
    patterns = Counter()
    for record in predictions.values():
        for mark in record["marks"]:
            if mark["correct"]:
                continue
            a, b = mark["expected_delta"], mark["proposal"]
            patterns[
                "state_or_plan_only"
                if a == b
                else "missed"
                if not b
                else "unsupported"
                if not a
                else "wrong_delta"
            ] += 1
    return {
        "with_expected_deltas": stats["slices"]["all"],
        "observed_failure_types": patterns,
    }


def ceiling(labels, anchors, cards):
    stats = Counter()
    indirect = {
        k: v["level"] for k, v in anchors.items() if v["level"] != "DIRECT_DRAFT"
    }
    for key, y in labels.items():
        eligible = not any(k.split(".")[0] in y["facts"] for k in indirect)
        last = cards[key]["marks"][-1]
        stats["total"] += 1
        stats["eligible"] += int(eligible)
        stats[y["topic"] + "_eligible"] += int(eligible)
        stats["eligible_joint"] += int(eligible and last["joint"])
        stats["correct_with_all_links"] += int(
            last["joint"]
            and last["rag"]["linked"] == last["rag"]["required"]
            and not last["rag"]["invalid"]
        )
    return {"indirect_steps": indirect, "archive_only": stats}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("result", type=Path)
    args = p.parse_args()
    sys.addaudithook(offline)
    data = read(args.result)
    inputs, gold, dialogs, labels, anchors = validate()
    require(
        data["sources"] is not None
        and data["benchmark"] == hash_file(HERE / "benchmark.lock.json")
        and data["candidate"] == candidate(),
        "Rerun benchmark with snapshots first",
    )
    from phisinglenai import agents

    require(Path(agents.__file__).resolve().parent == SRC, "Wrong agent installation")
    agents.__path__.append(str(OVERLAY))
    from phisinglenai.agents import guided, local_input

    require(
        all(Path(m.__file__).resolve().parent == OVERLAY for m in (guided, local_input))
        and data["matrix"] == test_matrix(guided),
        "Wrong selector",
    )
    report = {
        "result_sha256": hash_file(args.result),
        "confirmed_edits": pinned_edits(inputs, gold, guided, local_input),
        **with_known_changes(dialogs, labels, data["cases"]["guided"], guided),
        **ceiling(gold, anchors, data["cases"]["archive"]),
    }
    print(json.dumps(report, sort_keys=True, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
