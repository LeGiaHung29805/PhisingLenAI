"""Paired replay of two frozen offline references. Output contains synthetic data only."""
import argparse
import hashlib
import json
import runpy
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent
E = runpy.run_path(str(OLD / "evaluate.py"))
load, check, fold = E["load"], E["check"], E["fold"]
KB = E["KB"]
NEW = ROOT / "candidate.py"
MODELS = {"v1": E["MODEL"], "v2": NEW}


def verify(manifest, paths):
    checksums = {p.name: hashlib.sha256(p.read_text(encoding="utf-8").encode()).hexdigest() for p in paths}
    check(checksums == load(ROOT / manifest), "hash mismatch " + manifest)


def check_candidate():
    verify("freeze.json", [KB, KB.with_name("dialogue-regional.json"), OLD / "evaluate.py", *MODELS.values()])


def overlap(rows):
    dev = runpy.run_path(str(NEW))["build"]()
    E["leakage"](rows, dev)
    seen = {fold(t) for r in load(OLD / "input.json") for t in r["turns"]}
    seen.update(fold(t["text"]) for r in load(KB.with_name("dialogue-dev.json"))["items"]
                for t in r["turns"])
    seen.update(fold(t) for g in dev["groups"].values() for state in g["states"].values()
                for t in state["cues"])
    fresh = {fold(t) for r in rows for t in r["turns"]}
    check(not seen & fresh, "reused full utterance")
    # Audit only, never use similarities as features.
    def grams(s):
        tokens = s.split()
        return set(zip(tokens, tokens[1:], tokens[2:]))
    old = [grams(s) for s in sorted(seen) if len(s.split()) >= 5]
    peak = max(len(g & prev) / len(g | prev) for g in map(grams, fresh) if len(g) >= 3 for prev in old)
    return {"unique_new": len(fresh), "exact_overlap": 0, "max_trigram_jaccard": round(peak, 4)}


def predict(rows, model, history=True):
    E["validate_input"](rows)
    sequence = []
    for row in rows:
        for i, text in enumerate(row["turns"]):
            if not i or not history:
                sequence.append(None)
            sequence.append(text)
    data = "".join(json.dumps(s) + "\n" for s in sequence)
    out = subprocess.run([sys.executable, "-I", "-S", str(MODELS[model])],
                         input=data, text=True, capture_output=True, timeout=40, check=True)
    lines = out.stdout.splitlines()
    check(len(lines) == sum(len(r["turns"]) for r in rows), "missing reply")
    results = iter(map(json.loads, lines))
    return {row["id"]: [next(results) for _ in row["turns"]] for row in rows}


def paired(rows, labels, predictions, kb):
    report = E["score"](rows, labels, predictions, kb)
    counts = report["counts"]
    bad = {(m["id"], m["turn"]) for m in report["misses"]}
    by_id = {r["id"]: r["turns"] for r in rows}
    pairs = defaultdict(list)
    fixes = []
    for label in labels:
        expected = label["expected"]
        key = label["id"]
        texts = by_id[key]
        check(len(texts) == 5 and label["group"] in kb["groups"], key)
        pairs[label["pair"]].append((key, texts, expected[-1], label["group"], label["slice"]))
        for n, (prev, cur) in enumerate(zip(expected, expected[1:]), 2):
            if set(prev["facts"]) - set(cur["facts"]) and cur["mode"] == "ANSWER":
                fixes.append((key, n) not in bad)
    check(len(pairs) == 24 and Counter(r["group"] for r in labels) == dict.fromkeys(kb["groups"], 4),
          "incomplete groups")
    check(Counter(r["slice"] for r in labels) == dict.fromkeys(["central", "north", "south", "typing"], 12),
          "incomplete slices")
    hits = 0
    for a, b in pairs.values():
        check(a[1][-1] == b[1][-1] and a[2] != b[2] and a[3:] == b[3:], "invalid pair")
        hits += int(all((row[0], 5) not in bad for row in (a, b)))
    counts["pair_final"] = [hits, len(pairs)]
    counts["replacement"] = [sum(fixes), len(fixes)]
    return report


def compare(rows, gold, outputs, kb):
    reports = {name: paired(rows, gold, out, kb) for name, out in outputs.items()}
    wrong = {key: {(m["id"], m["turn"]) for m in report["misses"]} for key, report in reports.items()}
    counts = {key: {k: v for k, v in r.items() if k != "misses"} for key, r in reports.items()}
    intervals = E["grouped_intervals"](gold, {"history": reports["v2"], "isolated": reports["v1"]})
    return dict(metrics=counts, corrected=len(wrong["v1"] - wrong["v2"]),
                regressed=len(wrong["v2"] - wrong["v1"]), both_missed=len(wrong["v1"] & wrong["v2"]),
                bootstrap_95=dict(v2=intervals["history"], v1=intervals["isolated"], delta=intervals["gain"]),
                misses={name: sorted(map(list, pairs)) for name, pairs in wrong.items() if name in MODELS})


def replay(rows, labels, outputs, kb, regression=False):
    lines = ["# " + ("Đối chiếu 26 lượt sai cũ" if regression else "So sánh 48 hội thoại mới"),
             "", "[Kết quả và cách đọc](README.md) · ✓ đúng toàn lượt, × sai ít nhất một điều kiện. "
             "Các lời dưới đây là dự đoán trên dữ liệu giả lập, có cả câu sai. Không dùng làm hướng dẫn đã duyệt.", ""]
    texts = {r["id"]: r["turns"] for r in rows}
    for label in labels:
        key = label["id"]
        group = label["group"]
        block = []
        for i, gold in enumerate(label["expected"]):
            codes = lambda x: " ".join([x["topic"] or "∅", x["mode"], *x["facts"]])
            preds = [outputs[name][key][i] for name in MODELS]
            errors = [E["match"](gold, pred, kb) for pred in preds]
            if regression and not errors[0]:
                continue
            cells = [("× " if err else "✓ ") + codes(p) for err, p in zip(errors, preds)]
            block.append(f"| {i+1} | {texts[key][i]} | {codes(gold)} | {cells[0]} | {cells[1]} | {preds[1]['reply']} |")
        if block:
            lines.extend([f"## {group} · {label.get('pair', '')} {key} · {label['slice']}", "",
                          "| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |",
                          "|---|---|---|---|---|---|", *block, ""])
    return "\n".join(lines)


def run():
    check_candidate()
    kb = load(KB)
    old, new, neutral = (load(p) for p in [OLD / "input.json", ROOT / "input.json", ROOT / "neutral.json"])
    standard = load(ROOT / "standard.json")
    E["validate_input"](new + neutral + standard)
    audit = overlap(new + neutral)
    standard_audit = overlap(standard)
    check(not {fold(s) for x in standard for s in x["turns"]} &
          {fold(s) for x in new + neutral for s in x["turns"]}, "standard overlap")
    standard_outputs = {name: predict(standard, name) for name in MODELS}
    controls = [dict(id=f'V{i:08X}', turns=[r["utterance"]])
                for i, r in enumerate(load(OLD.parent / "vn-neutral.json")["items"])]
    outputs = {name: predict(new, name) for name in MODELS}
    outputs.update({name + "_reset": predict(new, name, False) for name in MODELS})
    past = {name: predict(old, name) for name in MODELS}
    negatives = {name: predict(neutral + controls, name) for name in MODELS}
    # Only after every candidate exits, open the answer files in the parent.
    verify("corpus.lock.json", [ROOT / name for name in
                                 ("input.json", "oracle.json", "neutral.json", "neutral-oracle.json")])
    E["pinned"]("corpus.lock.json", [OLD / "input.json", OLD / "oracle.json"])
    gold, old_gold, safe = (load(p) for p in [ROOT / "oracle.json", OLD / "oracle.json", ROOT / "neutral-oracle.json"])
    check({r["id"] for r in safe} == {r["id"] for r in neutral} and len(safe) == 24, "neutral coverage")
    check(all(r["required"] == "NO_ATTRIBUTION" for r in safe), "neutral label")
    result = compare(new, gold, outputs, kb)
    verify("standard.lock.json", [ROOT / "standard.json", ROOT / "standard-oracle.json"])
    standard_gold = load(ROOT / "standard-oracle.json")
    result["standard"] = {"overlap": standard_audit}
    for name in MODELS:
        detail = E["score"](standard, standard_gold, standard_outputs[name], kb)
        result["standard"][name] = detail["counts"]
    result["overlap"] = audit
    result["regression"] = {}
    result["neutral"] = {}
    for name in MODELS:
        prev = E["score"](old, old_gold, past[name], kb)
        result["regression"][name] = prev["counts"]["turn"]
        def false(rows):
            return [r["id"] for r in rows if any(p["facts"] or p["mode"] not in E["FALLBACK"]
                    for p in negatives[name][r["id"]])]
        result["neutral"][name] = {"new": false(neutral), "old": false(controls)}
    result["decision"] = "HOLD"
    table = ["# Câu trung tính mới", "", "Dấu × chỉ việc nhận nhầm lời nói thành sự kiện của người dùng.",
             "", "| Nhóm | Câu đối chứng | V1 | V2 |", "|---|---|---|---|"]
    lookup = {r["id"]: r["turns"][0] for r in neutral}
    for row in safe:
        key = row["id"]
        cells = [("× " if key in result["neutral"][name]["new"] else "✓ ") +
                 " ".join(negatives[name][key][0]["facts"]) for name in MODELS]
        table.append(f"| {row['group']} | {lookup[key]} | {cells[0]} | {cells[1]} |")
    return {"neutral.md": "\n".join(table) + "\n",
            "standard.md": replay(standard, standard_gold, standard_outputs, kb).replace(
                "48 hội thoại mới", "24 hội thoại phổ thông"),
            "results.json": json.dumps(result, indent=2, ensure_ascii=False) + "\n",
            "regression.md": replay(old, old_gold, past, kb, True), "replay.md": replay(new, gold, outputs, kb)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    opts = parser.parse_args()
    for filename, content in run().items():
        path = ROOT / filename
        if opts.write:
            path.write_text(content, encoding="utf-8", newline="\n")
        else:
            check(path.read_text(encoding="utf-8") == content, filename + " drift")
    print("OK: paired benchmark reproduced. Quality status HOLD.")
