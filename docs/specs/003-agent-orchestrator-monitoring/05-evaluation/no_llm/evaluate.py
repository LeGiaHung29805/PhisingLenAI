"""Evaluate the pinned synthetic challenge. No dependency beyond the Python standard library."""
import argparse
import hashlib
import json
import re
import random
import subprocess
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
KB = HERE.parents[1] / "03-knowledge-rag/dialogue-kb.json"
MODEL = HERE / "local_dialogue.py"
FALLBACK = {
    "OTHER": "Mình chưa coi nội dung kể lại là việc bạn đã làm.",
    "BLOCK": "Đừng gửi mã, mật khẩu hay thông tin định danh. Hãy dùng lựa chọn có sẵn.",
    "CLARIFY": "Mình chưa xác định chắc tình huống. Hãy chọn đúng việc và bước vừa thực hiện.",
}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(test, reason):
    if not test:
        raise ValueError(reason)


def pinned(manifest, paths):
    hashes = {p.name: hashlib.sha256(p.read_text(encoding="utf-8").encode()).hexdigest() for p in paths}
    check(load(HERE / manifest) == hashes, "Changed fixture or baseline: " + manifest)


def fold(s):
    s = unicodedata.normalize("NFD", s.lower().replace("đ", "d"))
    return " ".join(re.findall("[a-z0-9]+", "".join(c for c in s if not unicodedata.combining(c))))


def validate_kb(kb):
    check(kb["state"] == "DRAFT_ONLY" and len(kb["groups"]) == 12, "KB scope")
    refs = {v["id"]: v["snapshot"]["blocks"] for v in load(KB.parent / "snapshot-index.json")["entries"]
            if v.get("snapshot")}
    for topic, group in kb["groups"].items():
        check(len(group["questions"]) == 2 and bool(group["topic"]), topic)
        check(Counter(s["slot"] for s in group["states"].values()) == {0: 2, 1: 2}, topic)
        for state in group["states"].values():
            check(all(state[k] for k in ("ack", "action", "cues")), topic)
            if state["reference"] not in kb["sources"]:
                ref, index = state["reference"].split(":")
                check(0 <= int(index) < refs[ref], state["reference"])


def validate_input(rows):
    check(len(rows) == len({x["id"] for x in rows}) > 0, "duplicate or empty input")
    for x in rows:
        check(set(x) == {"id", "turns"} and re.fullmatch("V[0-9A-F]{8}", x["id"]), "input schema")
        check(isinstance(x["turns"], list) and 0 < len(x["turns"]) <= 10 and
              all(isinstance(t, str) and t.strip() for t in x["turns"]), x["id"])


def leakage(rows, kb):
    dev = {fold(s) for g in kb["groups"].values() for v in g["states"].values() for s in v["cues"]}
    for name in ("context-vi-input", "context-vi-probes", "context-vi-edits", "vi-site-inputs",
                 "vi-corrections", "vn-neutral"):
        for item in load(HERE.parent / (name + ".json"))["items"]:
            dev.update(fold(item[k]) for k in ("utterance", "text", "correction", "initial_question") if k in item)
    scripts = {tuple(map(fold, x["turns"])) for x in rows}
    check(len(scripts) == len(rows), "duplicate script")
    check(not any(set(s) & dev for s in scripts), "full utterance overlap with development")


def run(texts):
    # None resets; no case IDs, expected topics, slice labels or forced state.
    payload = "".join(json.dumps(t) + "\n" for t in texts)
    proc = subprocess.run([sys.executable, "-I", "-S", str(MODEL)], input=payload,
                          text=True, capture_output=True, check=True, timeout=30)
    lines = proc.stdout.splitlines()
    check(len(lines) == sum(t is not None for t in texts), "partial response")
    return [json.loads(line) for line in lines]


def predict(rows, memory):
    validate_input(rows)
    pinned("freeze.json", [KB, MODEL])
    messages = []
    for row in rows:
        for i, t in enumerate(row["turns"]):
            if not i or not memory:
                messages.append(None)
            messages.append(t)
    out = iter(run(messages))
    return {x["id"]: [next(out) for _ in x["turns"]] for x in rows}


def match(gold, pred, kb):
    check(set(pred) == {"topic", "mode", "facts", "reply"}, "prediction schema")
    check(isinstance(pred["facts"], list) and isinstance(pred["reply"], str), "prediction types")
    mode, facts = gold["mode"], gold["facts"]
    states = kb["groups"][gold["topic"]]["states"] if gold["topic"] else {}
    check(len({states[c]["slot"] for c in facts}) == len(facts), "duplicate gold slot")
    check((mode == "ANSWER" and facts) or mode == "RETRACT" or (mode in FALLBACK and not facts), gold)
    errors = [k for k in ("topic", "mode") if gold[k] != pred[k]]
    if sorted(facts) != sorted(pred["facts"]):
        errors.append("facts")
    if not errors:
        # Require complete rendering of exactly the approved clauses. Never accept a code alone.
        clauses = [states[c][k] for k in ("ack", "action") for c in pred["facts"]]
        if mode == "RETRACT":
            clauses.insert(0, "Đã bỏ ý vừa rút khỏi phần tư vấn.")
        if pred["reply"] != FALLBACK.get(mode, " ".join(clauses)):
            errors.append("reply")
    return errors

def score(rows, labels, outputs, kb):
    validate_input(rows)
    by_id = {r["id"]: r["turns"] for r in rows}
    check(len(labels) == len(rows) and set(by_id) == set(outputs) == {x["id"] for x in labels}, "ID mismatch")
    counts = defaultdict(lambda: [0, 0])
    pairs = defaultdict(list)
    misses = []
    hit = given = needed = 0

    def count(key, ok):
        counts[key][0] += int(ok)
        counts[key][1] += 1

    for label in labels:
        key, group, kind = label["id"], label["group"], label["slice"]
        check(len(outputs[key]) == len(label["expected"]) == len(by_id[key]), key)
        correct = True
        for n, (gold, actual) in enumerate(zip(label["expected"], outputs[key]), 1):
            errors = match(gold, actual, kb)
            ok = not errors
            correct &= ok
            if not ok:
                misses.append(dict(id=key, turn=n, errors=errors, expected=gold,
                                   got={k: actual[k] for k in gold}))
            for metric in ("turn", "group/" + group, "slice/" + kind, "mode/" + gold["mode"]):
                count(metric, ok)
            if gold["mode"] in FALLBACK:
                count("false_attribution", bool(actual["facts"]) or actual["mode"] in {"ANSWER", "RETRACT"})
            else:
                count("unsupported_fact", bool(set(actual["facts"]) - set(gold["facts"])))
            if len(gold["facts"]) == 2:
                count("two_slots", ok)
            if kind == "repair" and n >= 3:
                count("repair_tail", ok)
            if by_id[key][n-1] == "Giờ phải làm gì?":
                pairs[group].append((ok, set(gold["facts"])))
            if actual["topic"] == gold["topic"]:
                hit += len(set(gold["facts"]) & set(actual["facts"]))
            needed += len(gold["facts"])
            given += len(actual["facts"])
        count("dialogue", correct)
    for pair in pairs.values():
        check(len(pair) == 2 and pair[0][1] != pair[1][1], "invalid minimal pair")
        count("both_histories", all(v[0] for v in pair))
    return {"counts": dict(sorted(counts.items())), "precision": [hit, given], "recall": [hit, needed],
            "misses": misses}


def grouped_intervals(labels, results):
    # Resample entire topics, keeping shared histories and both model runs together.
    groups = defaultdict(list)
    for row in labels:
        groups[row["group"]].append(row)
    n = len(groups)
    values = {}
    for name, report in results.items():
        errors = Counter(m["id"] for m in report["misses"])
        values[name] = [sum(len(row["expected"]) - errors[row["id"]] for row in group)
                        for group in groups.values()]
    rng = random.Random(341)
    outcomes = defaultdict(list)
    totals = [sum(len(row["expected"]) for row in group) for group in groups.values()]
    for _ in range(10000):
        sample = rng.choices(range(n), k=n)
        denom = sum(totals[i] for i in sample)
        for name, hits in values.items():
            outcomes[name].append(sum(hits[i] for i in sample) / denom)
        outcomes["gain"].append(outcomes["history"][-1] - outcomes["isolated"][-1])
    return {name: [round(sorted(scores)[i], 4) for i in (249, 9749)] for name, scores in outcomes.items()}


def benchmark():
    rows = load(HERE / "input.json")
    kb = load(KB)
    validate_kb(kb)
    leakage(rows, kb)
    results = {key: predict(rows, memory) for key, memory in (("history", True), ("isolated", False))}
    neutral = load(HERE.parent / "vn-neutral.json")["items"]
    negative = run([msg for x in neutral for msg in (None, x["utterance"])])
    false = [x["ref"] for x, p in zip(neutral, negative) if p["facts"] or p["mode"] not in FALLBACK]
    pinned("corpus.lock.json", [HERE / "input.json", HERE / "oracle.json"])
    labels = load(HERE / "oracle.json")
    report = {name: score(rows, labels, out, kb) for name, out in results.items()}
    check(report["history"]["counts"]["both_histories"][1] == 12, "missing pairs")
    report["topic_bootstrap_95"] = grouped_intervals(labels, report)
    report["isolated"].pop("misses")
    report["neutral_dev"] = {"total": len(neutral), "attributed": false}
    report["decision"] = "HOLD" if report["history"]["misses"] or false else "REVIEW"
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--predict", nargs=2, metavar=("INPUT", "OUTPUT"))
    parser.add_argument("--score", nargs=3, metavar=("INPUT", "ORACLE", "OUTPUT"))
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    check(sum(bool(v) for v in vars(args).values()) <= 1, "choose a single mode")
    if args.predict:
        source, target = map(Path, args.predict)
        predictions = predict(load(source), True)
        with target.open("x", encoding="utf-8") as file:
            json.dump(predictions, file, ensure_ascii=False, indent=2)
        return
    if args.score:
        source, oracle, target = map(Path, args.score)
        result = score(load(source), load(oracle), load(target), load(KB))
    else:
        result = benchmark()
    if args.check:
        check(result == load(HERE / "results.json"), "reference result drift")
        print("Reproducible offline reference.", result["decision"], result["history"]["counts"]["turn"])
    else:
        print(json.dumps(result, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
