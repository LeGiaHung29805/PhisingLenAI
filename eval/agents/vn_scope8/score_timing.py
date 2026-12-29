"""Post-freeze accounting erratum. Preserve the exact frozen grader and all measured rows."""

import argparse
import inspect
import json
from collections import Counter, defaultdict
from pathlib import Path

import score
from run import BASE, ReviewIndex, check_lock, fingerprint, journal, predict, read
from score import ARMS, check, comparison, evidence, grade, grounded, times, unpack


def valid_prefix(out, selected):
    """Two cumulative counters. A single send can be at either response."""
    counts = tuple(x["calls"] for x in out)
    return all(type(n) is int for n in counts) and (
        counts in ((0, 1), (1, 1)) if selected else counts == (0, 0)
    )


def verify_timing(ref):
    check_lock()
    old = 'all(x["calls"] == int(name == "selective" and uid in plan) for x in out)'
    new = 'valid_prefix(out, name == "selective" and uid in plan)'
    before = inspect.getsource(score.calculate)
    check(before.count(old) == 1 and before.replace(old, new) == inspect.getsource(calculate),
          "only the budget assertion may differ")
    idx = ReviewIndex(ref / "data/raw/agent-vn/vn5-sources")
    calls, route = journal(), read("route.json")
    check(set(calls) == set(route), "missing calls")
    records = unpack("selective")
    timing = Counter()
    for row in read("input.json"):
        uid = row["id"]
        sent = []

        def resolve(query):
            # Agent safely swallows provider exceptions. Validate *outside* the callback.
            sent.append(fingerprint(query))
            event = calls[uid]
            if event["status"] == "OK":
                return {int(i): None if code == "UNKNOWN" else code
                        for i, code in event["result"].items()}

        expected = predict(row["turns"], idx, selective=True, resolve=resolve)
        check(sent == ([route[uid]] if uid in route else []), "wrong call or hash")
        if sent:
            check(calls[uid]["hash"] == sent[0] and calls[uid]["sent"] is True, "missing receipt")
        observed = records[uid]
        check(expected["ops"] == observed["ops"] and expected["outputs"] == observed["outputs"],
              "operation, response or time of first call changed")
        timing[tuple(o["calls"] for o in observed["outputs"])] += 1
    print("Verified cumulative send counts from independent replay", dict(timing))


def calculate(ref):
    check_lock()
    claims, sources, proof = evidence(ref)
    arms = {arm: unpack(arm) for arm in ARMS}
    labels = read("labels.json")
    calls = journal()
    plan = read("route.json")
    check(set(calls) == set(plan) <= set(labels), "schedule")
    check(all(set(data) == set(labels) for data in arms.values()), "coverage")
    groups = defaultdict(list)
    rows = []
    for uid, y in labels.items():
        row = {"id": uid, **y, "called": uid in calls}
        groups[y["family"]].append(row)
        for name, data in arms.items():
            out = data[uid]["outputs"]
            if name != "vn71":
                check(
                    valid_prefix(out, name == "selective" and uid in plan),
                    "send budget",
                )
            row[name] = [grade(y, o, k) for k, o in enumerate(out)]
            if name != "vn71":
                for k, o in enumerate(out):
                    row[name][k]["rag"] = grounded(y, o, claims, sources)
        rows.append(row)

    def aggregate(selected):
        scores = {}
        for name in ARMS:
            checkpoints = [item for x in selected for item in x[name]]
            final = [x[name][1] for x in selected]
            pairs = defaultdict(list)
            for x in selected:
                pairs[x["family"]].extend(z["joint"] for z in x[name])
            stats = {
                k: sum(x[k] for x in final)
                for k in (
                    "context",
                    "action",
                    "joint",
                    "stale",
                    "lost",
                    "abstain",
                    "wrong_topic",
                    "critical",
                )
            }
            stats.update(
                n=len(selected),
                intervention=sum(x[name][0]["joint"] for x in selected),
                four=sum(len(g) == 4 and all(g) for g in pairs.values()),
                joint_steps=sum(x["joint"] for x in checkpoints),
                critical_steps=sum(x["critical"] for x in checkpoints),
            )
            if name != "vn71":
                for field, items in (("rag_final", final), ("rag_all", checkpoints)):
                    counts = Counter()
                    for item in items:
                        counts.update(item["rag"])
                    stats[field] = dict(counts)
                    stats[field]["strict"] = sum(
                        bool(z["joint"] and z["rag"]["fully_direct"]) for z in items
                    )
            scores[name] = stats
        return scores

    pairs = {
        k: {arm: all(y["joint"] for x in family for y in x[arm]) for arm in ARMS}
        for k, family in groups.items()
    }
    stats = dict(
        overall=aggregate(rows),
        paired={
            a + "_to_" + b: comparison(pairs, a, b)
            for a, b in [("local", "selective"), ("vn71", "local"), ("vn71", "selective")]
        },
        evidence=proof,
        statuses=dict(Counter(x["status"] for x in calls.values())),
        decisions=dict(Counter(arms["selective"][uid]["outputs"][-1]["status"] for uid in plan)),
        tokens=sum(x.get("tokens", 0) for x in calls.values()),
        attempts=len(calls),
        sent=sum(x.get("sent", False) for x in calls.values()),
        provider_ms=times([x["ms"] for x in calls.values() if "ms" in x]),
        elapsed_ms={a: times([u["ms"] for u in data.values()]) for a, data in arms.items()},
    )
    for key in ("topic", "style", "branch", "noise", "called", "target"):
        stats[key] = {
            str(k): aggregate([x for x in rows if x[key] == k]) for k in sorted({x[key] for x in rows})
        }
    for name, obj in (("metrics", stats), ("pairs", pairs), ("diagnostics", rows)):
        (BASE / (name + ".json")).write_text(
            json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2 if name == "metrics" else None)
            + "\n",
            encoding="utf8",
            newline="\n",
        )
    print(json.dumps(stats["overall"], indent=1))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--ref", type=Path, required=True)
    ref = p.parse_args().ref
    verify_timing(ref)
    calculate(ref)
