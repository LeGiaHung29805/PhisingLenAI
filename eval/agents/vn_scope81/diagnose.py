"""Retrospective analysis. Preserve the frozen arms, never reuse a provider reply for an edited input."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from author import ADDS, wording
from runner import BASE, PREVIOUS, Agent, check_lock, index, read

# isort: split

from check import fold
from measure import grade, grounded, oracle, unpack
from regression import read_set
from score import check

from phisinglenai.agents.revision_scope import ScopedProposal

CATEGORIES = {
    "topic": "Sai hoặc chưa nhận diện chủ đề",
    "recap": "Câu chốt làm thay đổi trạng thái đã đúng",
    "wrong_op": "Không nhận đúng thao tác sửa hoặc rút",
    "stale": "Còn dữ kiện cũ sau xử lý thao tác",
    "missing_before": "Trường cần giữ đã sai hoặc thiếu từ trước",
    "lost": "Có trường đúng trước can thiệp nhưng mất khi cập nhật",
    "abstain": "Vướng xác nhận, xung đột hoặc thiếu cách diễn đạt",
    "wrong_value": "Gán sai giá trị thay thế hoặc thiếu hành động",
}


def explain(y, before, mark, out, first, operation):
    if mark["joint"]:
        return "pass"
    if first["joint"]:
        return "recap"
    if mark["wrong_topic"]:
        return "topic"
    if (y["branch"] == "withdraw" and operation != "RETRACT") or (
        y["branch"] == "edit" and operation in ("RETRACT", "IGNORE", "WITHDRAWN", "RECAP")
    ):
        return "wrong_op"
    if mark["stale"]:
        return "stale"
    if y["keep"] not in before and mark["lost"]:
        return "missing_before"
    if y["keep"] not in out["facts"] and y["keep"] in before:
        return "lost"
    return "abstain" if mark["abstain"] else "wrong_value"


def core(turns, style):
    # The author uses one of these lead-ins for the second factual observation.
    starts = tuple(fold(wording(s, style)) + " " for s in ADDS)
    middle = [s for s in turns[1:-2] if fold(s).startswith(starts)]
    check(len(middle) == 1, "cannot isolate factual turns")
    return [turns[0], *middle, *turns[-2:]]


def probe(agent, turns):
    replies = []
    before = []
    for pos, x in enumerate(turns):
        if pos == len(turns) - 2:
            before = sorted(agent.facts.values())
        agent.ingest(x)
        if pos >= len(turns) - 2:
            replies.append(agent.respond())
    return replies, before


def dev_crosscheck(ref, lite, idx):
    scores = {}
    for name, folder, gold, pin in (
        ("vn8", PREVIOUS, "labels.json", "data.lock.json"),
        ("lite240", lite, "labels.json", "lock.json"),
        ("vn71", ref / "eval/agents/vn_scope7_1", "oracle.json", "data.lock.json"),
    ):
        y = read_set(folder, gold, pin)
        if name == "vn71":
            y = {r["id"]: r["expected"][-1] for r in y}
        counts = Counter()
        for row in read_set(folder, "input.json", pin):
            gold_row = y[row["id"]]
            scores_case = []
            for cls in (Agent, ScopedProposal):
                out = probe(cls(idx), row["turns"])[0][1]
                scores_case.append(
                    out["topic"] == gold_row["topic"]
                    and out["mode"] == gold_row.get("mode", "ANSWER")
                    and out["facts"] == sorted(gold_row["facts"])
                )
            old, new = scores_case
            counts.update(
                n=1, before=int(old), after=int(new), wins=int(new and not old), loss=int(old and not new)
            )
        scores[name] = dict(counts)
    return scores


def report(ref, lite):
    check_lock(True)
    idx = index(ref)
    claims, _ = oracle(ref)
    labels = read("labels.json")
    frozen = {arm: unpack(arm) for arm in ("local", "selective")}
    diagnostics = {x["id"]: x for x in read("diagnostics.json")}
    groups = defaultdict(list)
    reason_counts = defaultdict(Counter)
    per_case = []
    counts = Counter()
    rag = Counter()
    source = defaultdict(Counter)
    groupings = defaultdict(Counter)
    for row in read("input.json"):
        uid = row["id"]
        y = labels[uid]
        diag = diagnostics[uid]
        turns = row["turns"]
        original, before = probe(Agent(idx), turns)
        check(original == frozen["local"][uid]["outputs"], "local replay")
        clean, _ = probe(Agent(idx), core(turns, y["style"]))
        stripped = grade(y, clean[1], 1)["joint"]
        proposal = ScopedProposal(idx)
        after, _ = probe(proposal, turns)
        for pos, out in enumerate(after):
            mark = grade(y, out, pos)
            counts["steps"] += int(mark["joint"])
            counts["stale_steps"] += int(mark["stale"])
            groups[y["family"]].append(mark["joint"])
        final = grade(y, after[1], 1)
        refhit = grounded(y, after[1], claims)
        rag.update(refhit)
        rag["strict"] += int(final["joint"] and refhit["all_direct"])
        baseline = diag["local"][1]
        selected = diag["selective"][1]
        counts.update(
            joint=int(final["joint"]),
            ask=int(final["abstain"]),
            stale=int(final["stale"]),
            wrong_topic=int(final["wrong_topic"]),
            lost=int(final["lost"]),
            losses=int(baseline["joint"] and not final["joint"]),
            gains=int(not baseline["joint"] and final["joint"]),
            negative_transfer=int(selected["joint"] and not final["joint"]),
            ablation_gain=int(not baseline["joint"] and stripped),
            ablation_loss=int(baseline["joint"] and not stripped),
            recovered_from_stale=int(selected["stale"] and final["joint"]),
            ask_after_stale=int(selected["stale"] and final["abstain"]),
            failed_after_stale=int(selected["stale"] and not final["joint"] and not final["abstain"]),
        )
        for k in ("branch", "topic", "style"):
            groupings[y[k]].update(
                n=1, joint=int(final["joint"]), ask=int(final["abstain"]), stale=int(final["stale"])
            )
        reason = {}
        for name, arm in frozen.items():
            sample = arm[uid]
            reply = sample["outputs"][1]
            marks = diag[name]
            category = explain(y, before, marks[1], reply, marks[0], sample["ops"][-2])
            reason_counts[name][category] += 1
            reason[name] = category
            for binding in reply["review"]:
                links = 1 + len(binding.get("additional", []))
                if binding["code"] not in y["facts"]:
                    source[name]["misplaced"] += links
                elif binding.get("additional") and binding["level"] == "DIRECT_DRAFT":
                    source[name]["new_direct"] += 1
            if marks[1]["stale"]:
                reason_counts[name]["old_in_" + reply["mode"]] += 1
        if (
            not selected["joint"]
            or not baseline["joint"]
            or not final["joint"]
            or not diag["selective"][0]["joint"]
        ):
            per_case.append(
                {
                    "id": uid,
                    "family": y["family"],
                    "branch": y["branch"],
                    "before": before,
                    "wanted": y["facts"],
                    "operation": frozen["selective"][uid]["ops"][-2],
                    "reasons": frozen["selective"][uid]["reasons"],
                    "selective": frozen["selective"][uid]["outputs"][1]["facts"],
                    "stage": reason,
                    "had_old": selected["stale"],
                    "called": diag["called"],
                    "local_without_noise": stripped,
                    "after": after[1]["facts"],
                    "after_mode": after[1]["mode"],
                    "after_correct": final["joint"],
                }
            )
    counts["four"] = sum(len(g) == 4 and all(g) for g in groups.values())
    for arm in source:
        check(
            source[arm]["misplaced"] == read("metrics.json")["overall"][arm]["rag"]["wrong_source"],
            "source attribution",
        )
    stats = {
        "stages": reason_counts,
        "proposal": counts,
        "slices": groupings,
        "older": dev_crosscheck(ref, lite, idx),
        "rag": rag,
        "frozen_sources": source,
        "definitions": CATEGORIES,
        "cases": per_case,
    }
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ref", type=Path, required=True)
    parser.add_argument("--lite", type=Path, required=True)
    args = parser.parse_args()
    data = report(args.ref, args.lite)
    (BASE / "after_review.json").write_text(
        json.dumps(data, ensure_ascii=False, sort_keys=True, indent=1) + "\n",
        encoding="utf8",
        newline="\n",
    )
    print(json.dumps({k: data[k] for k in ("stages", "proposal", "rag", "older", "frozen_sources")}))
