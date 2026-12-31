"""Independent checks on displayed action obligations, trace provenance and paired outcomes."""

import argparse
import json
import random
from collections import Counter, defaultdict
from math import ceil
from pathlib import Path

from rubric import CHECKS
from rubric import score as action_errors
from run import BASE, canonical, check_lock, digest, journal, read, version71

ARMS = ("vn71", "local", "selective")
LEVELS = {"DIRECT_DRAFT": "direct", "CONTEXT": "context", "GAP": "missing"}


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def evidence(ref):
    # Use the original VN5 verifier, not the candidate's index or metadata.
    import runpy

    version71(ref)
    module = runpy.run_path(str(ref / "eval/agents/vn_scope5/evidence.py"))
    oracle = module["Review"](raw=True)
    raw = json.loads((module["SOURCE"]).read_text(encoding="utf-8-sig"))
    sources = {row["id"]: row["payload_sha256"] for row in raw["sources"]}
    return oracle.claims, sources, oracle.counts


def unpack(name):
    data = read(name + ".json")
    table = data["replies"]
    check(all(digest(canonical(v)) == k for k, v in table.items()), "reply drift")
    rows = data["turns"]
    for x in rows.values():
        check(len(x["outputs"]) == 2, "missing checkpoints")
        x["outputs"] = [table[i] for i in x["outputs"]]
    return rows


def grounded(gold, output, claims, sources):
    expected = {(code, step) for code in gold["facts"] for step in CHECKS[code]}
    result = Counter(required=len(expected))
    seen = set()
    check(output.get("publishable") is False, "publishing path")
    for item in output["review"]:
        code, step = item["code"], item["step"]
        key = (code, step)
        claim = claims.get((gold["topic"], code, step))
        loc = item.get("locator")
        result["returned"] += int(loc is not None)
        if key in seen or key not in expected or not claim:
            result["wrong"] += 1
            result["wrong_source"] += int(loc is not None)
            continue
        seen.add(key)
        ok = claim["action_sha256"] == item["action_sha256"] and item["level"] == claim["level"]
        if loc is not None:
            ok = (
                ok
                and bool(claim["locators"])
                and loc == claim["locators"][0]
                and item.get("payload") == sources[loc["source"]]
            )
        else:
            ok = ok and not claim["locators"]
        # Require the bound action to be present in the actual utterance.
        if ok:
            ok = displays(output["reply"], claim["action_sha256"])
        if ok:
            result[LEVELS[item["level"]]] += 1
            result["correct_source"] += int(loc is not None)
        else:
            result["wrong"] += 1
            result["wrong_source"] += int(loc is not None)
    result["absent"] = len(expected - seen)
    result["fully_direct"] = int(result["direct"] == len(expected) and not result["wrong"])
    return result


from functools import lru_cache


@lru_cache(maxsize=256)
def phrases(text):
    # The reference guides are one or two sentences long.
    parts = text.split(". ")
    return {
        digest(". ".join(parts[i:j]).rstrip(".") + ".")
        for i in range(len(parts))
        for j in range(i + 1, min(i + 3, len(parts) + 1))
    }


def displays(text, sha):
    return sha in phrases(text)


def grade(y, out, position):
    mode = "RETRACT" if y["branch"] == "withdraw" and position == 0 else "ANSWER"
    errors = action_errors(dict(y, mode=mode), out["reply"])
    actual = set(out["facts"])
    predicted = out["mode"] == mode and out["topic"] == y["topic"] and actual == set(y["facts"])
    return dict(
        context=predicted,
        action=not errors,
        joint=predicted and not errors,
        errors=errors,
        stale=y["old"] in actual or "unexpected:" + y["old"] in errors,
        lost=y["keep"] not in actual,
        abstain=out["mode"] == "CLARIFY",
        wrong_topic=y["topic"] != out["topic"],
        critical=any(x.startswith("critical:") for x in errors),
    )


def times(rows):
    return (
        {str(q): round(sorted(rows)[ceil(q / 100 * len(rows)) - 1], 3) for q in (50, 95, 99)}
        if rows
        else {}
    )


def comparison(pairs, a, b):
    deltas = [int(x[b]) - int(x[a]) for x in pairs.values()]
    rng = random.Random(832104)
    draws = sorted(sum(rng.choices(deltas, k=len(deltas))) / len(deltas) for _ in range(10000))
    return dict(
        gain=deltas.count(1),
        loss=deltas.count(-1),
        delta=sum(deltas) / len(deltas),
        both=sum(x[a] and x[b] for x in pairs.values()),
        neither=sum(not (x[a] or x[b]) for x in pairs.values()),
        ci95=[draws[249], draws[9749]],
    )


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
                    all(x["calls"] == int(name == "selective" and uid in plan) for x in out),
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
    calculate(p.parse_args().ref)
