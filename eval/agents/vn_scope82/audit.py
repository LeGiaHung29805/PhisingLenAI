"""Read-only case ledger for the closed trial. Does not change the grading rules."""

import json
from collections import Counter
from pathlib import Path

from measure import unpack
from runner import BASE, check_lock, index, journal, read

from phisinglenai.agents.revision_scope import ScopedProposal
from phisinglenai.agents.vn_scope82 import Agent


def read_old(path):
    return json.loads((BASE.parent / "vn_scope81" / path).read_text(encoding="utf8"))


def timeline(agent, turns):
    history = []
    for line in turns:
        status = agent.ingest(line)
        history.append(
            {
                "status": status,
                "reason": agent.reasons[-1],
                "topic": agent.topic,
                "facts": sorted(agent.facts.values()),
                "withdrawn": sorted(agent.removed),
                "pending": sorted(agent.pending),
                "hold": agent.hold,
            }
        )
    return history


def development(idx):
    cases = {row["id"]: row for row in read("development.json")["cases"]}
    for row in read_old("input.json"):
        if row["id"] not in cases:
            continue
        turns = row["turns"]
        old = timeline(ScopedProposal(idx), turns)
        new = timeline(Agent(idx), turns)
        entry = cases[row["id"]]
        changes = []
        for i, (a, b) in enumerate(zip(old, new, strict=True)):
            if all(a[k] == b[k] for k in ("topic", "facts", "withdrawn", "pending", "hold")):
                continue
            changes.append({"turn": i + 1, "old": a, "new": b})
        first = changes[0]
        reason = first["new"]["reason"]
        if first["old"]["status"] == "RETRACT" and first["new"]["status"] != "RETRACT":
            reason = "FALSE_DELETE"
        elif first["old"]["topic"] != first["new"]["topic"]:
            reason = "DOMAIN"
        entry.update(first_difference=reason, turns=turns, transition=first)
    return list(cases.values())


def trial(idx):
    local = unpack("local")
    selective = unpack("selective")
    calls = journal()
    inputs = {x["id"]: x["turns"] for x in read("input.json")}
    cases = []
    for row in read("diagnostics.json"):
        uid = row["id"]
        score = row["selective"][-1]
        if score["joint"]:
            continue
        final = selective[uid]["outputs"][-1]
        facts = set(final["facts"])
        if row["called"] and not score["abstain"]:
            reason = "AFTER_RESOLUTION"
        elif score["wrong_topic"]:
            reason = "TOPIC"
        elif score["stale"]:
            reason = "STALE"
        elif score["abstain"]:
            reason = "CLARIFY"
        elif row["keep"] not in facts:
            reason = "KEEP_LOST"
        else:
            reason = "OTHER"
        turns = inputs[uid]
        cases.append(
            {
                "id": uid,
                "case": row["family"],
                "branch": row["branch"],
                "topic": row["topic"],
                "reason": reason,
                "turns": turns,
                "local_history": timeline(Agent(idx), turns),
                "expected": row["facts"],
                "keep": row["keep"],
                "old": row["old"],
                "local": local[uid]["outputs"][-1]["facts"],
                "selective": final["facts"],
                "mode": final["mode"],
                "advice": final["reply"],
                "provider": calls.get(uid, {}).get("result"),
                "grade": score,
            }
        )
    return sorted(cases, key=lambda x: (x["topic"] != "JOB", x["case"], x["branch"]))


if __name__ == "__main__":
    import sys

    check_lock(True)
    idx = index(Path(sys.argv[1]))
    for name, rows, field in [
        ("fixed", development(idx), "first_difference"),
        ("remaining", trial(idx), "reason"),
    ]:
        print(name, len(rows), Counter(r[field] for r in rows))
        (BASE / (name + ".json")).write_text(
            json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf8", newline="\n"
        )
