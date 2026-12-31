"""Run both frozen versions and ablations. Only anonymous one-turn inputs reach inference."""

import json
import random
import runpy
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEAL = runpy.run_path(str(HERE / "seal.py"))
V4 = SEAL["prev"]["bench"]
load, read, check = SEAL["load"], SEAL["read"], SEAL["check"]
BASE = V4["BASE"]
TOPICS = V4["priority"]
MAIN = ("VN4", "VN5")
ROUTES = {"VN5": "hybrid", "rules": "rules", "bm25": "sparse", "gemini": "dense"}
FOCUS_CODES = frozenset(code for axes in TOPICS.values() for pair in axes for code in pair)


def predict(rows, strategy, reset=False):
    stream = []
    for row in rows:
        for i, text in enumerate(row["turns"]):
            if i == 0 or reset:
                stream.append("null")
            stream.append(json.dumps(text))
    proc = subprocess.run(
        [sys.executable, "-I", "-S", str(HERE / "agent.py"), strategy, "--trace"],
        input="\n".join(stream) + "\n",
        text=True,
        capture_output=True,
        check=False,
        timeout=120,
    )
    check(proc.returncode == 0, "isolated child failed: " + proc.stderr[:1000])
    lines = proc.stdout.splitlines()
    check(len(lines) == sum(len(row["turns"]) for row in rows), "incomplete predictions")
    records = iter(map(json.loads, lines))
    replies, traces = {}, {}
    for row in rows:
        rid = row["id"]
        replies[rid], traces[rid] = [], []
        for _ in row["turns"]:
            p, trace = next(records)
            check(
                set(trace)
                == {"top", "dense", "sparse", "eligible", "grounded", "used", "profiles", "status"},
                "trace",
            )
            check(
                set(trace["used"]) <= set(trace["grounded"]) <= set(trace["eligible"]) <= set(trace["top"]),
                "unbound action",
            )
            check(set(trace["used"]) <= set(p["facts"]), "unused feature in trace")
            replies[rid].append(p)
            traces[rid].append(trace)
    return replies, traces


def retrieval(pairs, traces, key="top"):
    # Only one opening per pair. Scope to the 12 priority documents before judging hits.
    rr, recall, top1, returned, negative = [], [], 0, 0, 0
    by_group = defaultdict(lambda: [0, 0])
    profile_coverage = 0
    for left, _ in pairs.values():
        group = left["group"]
        trace = traces[left["id"]][0]
        result = [k for k in trace[key] if k in FOCUS_CODES]
        returned += bool(result)
        if group not in TOPICS:
            negative += bool(result)
            continue
        gold = set(left["expected"][0]["facts"])
        profile_coverage += trace["profiles"] > 0
        check(gold and gold <= FOCUS_CODES, "missing retrieval label")
        hit = int(bool(result) and result[0] in gold)
        top1 += hit
        by_group[group][0] += hit
        by_group[group][1] += 1
        rr.append(next((1 / i for i, k in enumerate(result, 1) if k in gold), 0))
        recall.append(len(set(result) & gold) / len(gold))
    n = len(rr)
    weak = [
        (t, row["expected"][i])
        for pair in pairs.values()
        for row in pair
        for i, t in enumerate(traces[row["id"]])
        if t["used"]
    ]
    return {
        "priority_openings": n,
        "hit5": [sum(v > 0 for v in rr), n],
        "recall5": round(sum(recall) / n, 5),
        "mrr5": round(sum(rr) / n, 5),
        "priority_first": [top1, n],
        "first_per_returned": [top1, returned],
        "negative_candidates": [negative, len(pairs) - n],
        "by_topic": dict(sorted(by_group.items())),
        "with_profile": [profile_coverage, n],
        "weak_used_and_correct": [sum(set(t["used"]) <= set(g["facts"]) for t, g in weak), len(weak)],
        "statuses": dict(sorted(Counter(t["status"] for ts in traces.values() for t in ts).items())),
    }


def interval(values, *, seed, count):
    rng = random.Random(seed)
    n = len(values)
    draws = sorted(100 * sum(rng.choices(values, k=n)) / n for _ in range(count))
    return [round(draws[i], 2) for i in (count // 40 - 1, count - count // 40 - 1)]


def score(rows, predictions, traces, pairs, audit, helper):
    rubric = runpy.run_path(str(BASE / "actions.py"))["score"]
    Index = runpy.run_path(str(BASE / "rag.py"))["Index"]
    fixture, real = Index(fixture=True), Index()
    kb = load(V4["KB"] / "dialogue-kb.json")
    result = {
        "decision": "HOLD",
        "overlap": audit,
        "metrics": {},
        "sources": {},
        "retrieval": {},
        "gains": [],
        "losses": [],
        "both_failed": [],
        "both_passed": [],
        "ablation": {},
    }
    hits, errors, details = {}, {}, {}
    for name, pred in predictions.items():
        metrics, hits[name], errors[name], result["sources"][name] = V4["legacy"]["evaluate"](
            pairs, pred, helper["E"], kb, rubric, fixture, real
        )
        details[name] = V4["extended"](pairs, pred, metrics, hits[name], errors[name])
        result["metrics"][name] = dict(sorted(metrics.items()))
        if name in traces:
            result["retrieval"][name] = {
                "unfiltered": retrieval(pairs, traces[name]),
                "gated": retrieval(pairs, traces[name], "eligible"),
                "grounded": retrieval(pairs, traces[name], "grounded"),
            }
    delta, clustered = {}, defaultdict(list)
    data = {r["id"]: r["turns"] for r in rows}
    records = []
    for key, pair in pairs.items():
        diff = int(hits["VN5"][key]) - int(hits["VN4"][key])
        delta[key] = diff
        clustered[pair[0]["group"]].append(diff)
        result[
            "gains"
            if diff > 0
            else "losses"
            if diff < 0
            else "both_passed"
            if hits["VN5"][key]
            else "both_failed"
        ].append(key)
        for side, row in zip("AB", pair, strict=True):
            rid = row["id"]
            for i, text in enumerate(data[rid]):
                item = {
                    "pair": key,
                    "side": side,
                    "kind": row["kind"],
                    "style": row["style"],
                    "turn": i + 1,
                    "text": text,
                    "gold": row["expected"][i],
                }
                for name in MAIN:
                    err, adv = errors[name][rid][i]
                    item[name] = dict(
                        **predictions[name][rid][i],
                        errors=err,
                        advice_errors=adv,
                        obligation_errors=details[name][rid, i],
                    )
                item["retrieval"] = traces["VN5"][rid][i]
                records.append(json.dumps(item, ensure_ascii=False, separators=(",", ":")))
    result["delta_pp"] = round(sum(delta.values()) * 100 / len(delta), 2)
    result["pair_ci95_pp"] = interval(list(delta.values()), seed=4401, count=2000)
    result["topic_ci95_pp"] = interval(
        [sum(v) / len(v) for v in clustered.values()], seed=4048, count=10000
    )
    for name in ("rules", "bm25", "gemini"):
        improved = [k for k in pairs if hits["VN5"][k] and not hits[name][k]]
        lost = [k for k in pairs if not hits["VN5"][k] and hits[name][k]]
        changed = sum(
            a != b
            for rid in data
            for a, b in zip(predictions["VN5"][rid], predictions[name][rid], strict=True)
        )
        result["ablation"][name] = {
            "hybrid_gained": improved,
            "hybrid_lost": lost,
            "changed_turns": changed,
        }
    return {
        "results.json": json.dumps(result, indent=2, ensure_ascii=False) + "\n",
        "replay.jsonl": "\n".join(records) + "\n",
    }


def run():
    SEAL["verify"]("freeze.json")
    SEAL["verify"]("data.lock.json")
    helper = V4["helpers"]()
    rows = load(HERE / "input.json")
    helper["E"]["validate_input"](rows)
    predictions, traces = {}, {}
    for reset in (False, True):
        key = "VN4_reset" if reset else "VN4"
        predictions[key] = helper["predict"](rows, "VN4", reset)
    for name, strategy in ROUTES.items():
        predictions[name], traces[name] = predict(rows, strategy)
    predictions["VN5_reset"], _ = predict(rows, "hybrid", reset=True)
    SEAL["verify"]("freeze.json")
    SEAL["verify"]("data.lock.json")
    pairs, audit = SEAL["validate"](rows, load(HERE / "oracle.json"))
    return score(rows, predictions, traces, pairs, audit, helper)


if __name__ == "__main__":
    for file, text in run().items():
        if sys.argv[1:] == ["--write"]:
            with (HERE / file).open("x", encoding="utf8", newline="\n") as f:
                f.write(text)
        else:
            check(read(HERE / file) == text, file + " drift")
    print("VN4 vs VN5 and retrieval controls reproduced. HOLD.")
