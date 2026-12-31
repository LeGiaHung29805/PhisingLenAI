"""Prospective, local-only REVIEW vs V2 challenge. The oracle stays in the scorer."""
import argparse
import hashlib
import json
import random
import runpy
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent
V2 = OLD / "v2"
KB = OLD.parents[1] / "03-knowledge-rag"
MODELS = {"V2": V2 / "candidate.py", "REVIEW": V2 / "review.py"}
ARTIFACTS = [KB / f"dialogue-{slug}.json" for slug in ("kb", "regional", "review")]
ARTIFACTS += [OLD / "local_dialogue.py", OLD / "evaluate.py", *MODELS.values()]


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(p):
    return p.read_text(encoding="utf-8")


def load(p):
    return json.loads(read(p))


def locked(name, files):
    check(load(HERE / name) == {p.name: hashlib.sha256(read(p).encode()).hexdigest() for p in files}, name)


locked("freeze.json", ARTIFACTS)
E = runpy.run_path(str(OLD / "evaluate.py"))


def predict(rows, model, reset=False):
    E["validate_input"](rows)
    # No ID, labels, forced state, hints or future turns in the current request.
    stream = []
    for r in rows:
        for i, text in enumerate(r["turns"]):
            if not i or reset:
                stream.append("null")
            stream.append(json.dumps(text))
    proc = subprocess.run([sys.executable, "-I", "-S", str(MODELS[model])],
                          input="\n".join(stream) + "\n", text=True, capture_output=True,
                          check=True, timeout=90)
    lines = proc.stdout.splitlines()
    check(len(lines) == sum(len(r["turns"]) for r in rows), "incomplete run")
    replies = iter(map(json.loads, lines))
    return {r["id"]: [next(replies) for _ in r["turns"]] for r in rows}


def audit(rows):
    fold = E["fold"]
    E["leakage"](rows, load(ARTIFACTS[0]))
    previous = {fold(t) for p in (OLD / "input.json", V2 / "input.json", V2 / "neutral.json",
                                  V2 / "standard.json") for r in load(p) for t in r["turns"]}
    previous.update(fold(t["text"]) for d in load(KB / "dialogue-dev.json")["items"] for t in d["turns"])
    fresh = {fold(t) for r in rows for t in r["turns"]}
    check(not fresh & previous, "reused utterance")
    def grams(s):
        w = s.split()
        return set(zip(w, w[1:], w[2:]))
    old = [grams(t) for t in previous if len(t.split()) >= 5]
    peak = max(len(a & b) / len(a | b) for a in map(grams, fresh) if len(a) >= 3 for b in old)
    cues = load(ARTIFACTS[1])["cues"]
    check(not fresh & {fold(t) for group in cues.values() for t in group}, "full cue")
    return dict(unique_texts=len(fresh), history_overlap=0, max_trigram_jaccard=round(peak, 4))


def validate(rows, labels, kb):
    E["validate_input"](rows)
    by_id = {r["id"]: r["turns"] for r in rows}
    check(len(rows) == len(labels) == 480 and {x["id"] for x in labels} == set(by_id), "coverage")
    pairs = defaultdict(list)
    unique = defaultdict(set)
    for label in labels:
        turns = by_id[label["id"]]
        answers = label["expected"]
        check(3 <= len(turns) == len(answers) <= 6, label["id"])
        roles = [item["role"] for item in answers]
        check(roles[0] == "anchor" and roles[-1] == "final" and roles.count("contrast") == 1, roles)
        for s, item in zip(turns, answers):
            check(item["topic"] == label["group"], "topic")
            states = kb["groups"][label["group"]]["states"]
            check(len({states[f]["slot"] for f in item["facts"]}) == len(item["facts"]), "label conflict")
            unique[item["role"]].add(E["fold"](s))
        pairs[label["family"]].append(label)
    check(len(pairs) == len(unique["anchor"]) == 240 and len(unique["contrast"]) == 480, "duplicate root")
    for a, b in pairs.values():
        check(all(a[k] == b[k] for k in ("group", "kind", "register", "band")), a["family"])
        x, y = by_id[a["id"]], by_id[b["id"]]
        pos = [i for i, t in enumerate(a["expected"]) if t["role"] == "contrast"]
        check(len(x) == len(y) and [i for i in range(len(x)) if x[i] != y[i]] == pos, a["family"])
        check(a["expected"][-1] != b["expected"][-1], "indistinct pair")
    for g in kb["groups"]:
        roots = [p[0] for p in pairs.values() if p[0]["group"] == g]
        check(Counter(x["band"] for x in roots) == dict.fromkeys(range(1, 5), 5), g)
        check(Counter(x["register"] for x in roots) ==
              dict.fromkeys(["north", "central", "south", "typing", "standard"], 4), g)
    return pairs


def score(rows, labels, predictions, kb):
    check({r["id"] for r in rows} == set(predictions), "predictions")
    pairs = validate(rows, labels, kb)
    counts = defaultdict(lambda: [0, 0])
    hits, full, marks = {}, {}, {}
    def measure(name, value):
        counts[name][0] += int(value)
        counts[name][1] += 1

    for label in labels:
        key, gold = label["id"], label["expected"]
        check(len(gold) == len(predictions[key]), key)
        marks[key] = []
        for truth, actual in zip(gold, predictions[key]):
            errors = E["match"](truth, actual, kb)
            marks[key].append(errors)
            for name in ("turn", "role/" + truth["role"], "mode/" + truth["mode"],
                         "turn_register/" + label["register"], "turn_group/" + label["group"]):
                measure(name, not errors)
            if truth["mode"] in E["FALLBACK"]:
                attributed = bool(actual["facts"]) or actual["mode"] not in E["FALLBACK"]
                measure("false_attribution", attributed)
                measure("false/" + truth["mode"], attributed)
                if truth["role"] == "contrast":
                    measure("false_contrast", attributed)
                    measure("false_kind/" + label["kind"], attributed)
                    final = predictions[key][-1]
                    measure("extra_after_negative", bool(set(final["facts"]) - set(gold[-1]["facts"])))
            else:
                missing = bool(set(truth["facts"]) - set(actual["facts"]))
                measure("missing", missing)
                measure("extra", bool(set(actual["facts"]) - set(truth["facts"])))
                if truth["role"] == "contrast":
                    measure("missed_update", missing)
                    if label["kind"] == "mixed":
                        measure("mixed_update_missed", missing)
        full[key] = not any(marks[key])
        measure("dialogue", full[key])
    for family, pair in pairs.items():
        a = pair[0]
        ok = all(not marks[item["id"]][-1] for item in pair)
        hits[family] = ok
        measure("both_final", ok)
        measure("both_full", all(full[item["id"]] for item in pair))
        for kind in ("group", "register", "kind"):
            measure(kind + "/" + a[kind], ok)
    return dict(sorted(counts.items())), hits, marks


def delta(pairs, first, second):
    groups = defaultdict(int)
    for family, pair in pairs.items():
        groups[pair[0]["group"]] += int(second[family]) - int(first[family])
    rand = random.Random(2407)
    sample = sorted(sum(rand.choices(list(groups.values()), k=12)) / 240 for _ in range(10000))
    return dict(gained=[k for k in first if second[k] and not first[k]],
                lost=[k for k in first if first[k] and not second[k]],
                both_pass=sum(first[k] and second[k] for k in first),
                both_fail=sum(not first[k] and not second[k] for k in first),
                delta_pp=round(100 * sum(groups.values()) / 240, 2),
                ci95_pp=[round(100 * sample[i], 2) for i in (249, 9749)])

def replay(rows, pairs, predictions, marks, results):
    by_id = {r["id"]: r["turns"] for r in rows}
    groups = defaultdict(list)
    for family, pair in pairs.items():
        a = pair[0]
        g = a["group"]
        lines = groups[g]
        if not lines:
            lines.extend([f"# {g} · 20 tình huống đối chiếu", "", "[Báo cáo chung](../README.md) · "
                          "Dòng chung xuất hiện ở cả hai nhánh. × đánh dấu sai cả khi chỉ thiếu một ý. "
                          "Các câu dưới đây là dữ liệu thử, có cả lỗi tư vấn.", ""])
        state = next((k for k in ("gained", "lost") if family in results[k]), None)
        verdict = {"gained": "REVIEW cải thiện", "lost": "REVIEW giảm"}.get(state)
        if not verdict:
            verdict = "cùng đúng" if all(not marks["V2"][x["id"]][-1] for x in pair) else "cùng trượt"
        lines.extend([f"## {family} · {a['register']} · {a['kind']} · {verdict}", "",
                      "| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |",
                      "|---|---|---|---|---|---|"])
        def codes(obj):
            return " ".join([obj["topic"] or "∅", obj["mode"], *obj["facts"]])
        for side, label in zip("AB", pair):
            key = label["id"]
            for i, t in enumerate(label["expected"]):
                if side == "B" and t["role"] == "anchor":
                    continue
                cells = []
                for version in MODELS:
                    pred = predictions[version][key][i]
                    cells.append(("× " if marks[version][key][i] else "✓ ") + codes(pred))
                tag = "A+B" if t["role"] == "anchor" else side
                lines.append(f"| {tag} | {i+1} | {by_id[key][i]} | {codes(t)} | {cells[0]} | {cells[1]} |")
        lines.append("")
    return {"cases/" + g + ".md": "\n".join(lines) for g, lines in groups.items()}


def benchmark():
    rows = load(HERE / "input.json")
    audit_result = audit(rows)
    predictions = {model + ("_reset" if reset else ""): predict(rows, model, reset)
                   for model in MODELS for reset in (False, True)}
    locked("corpus.lock.json", [HERE / "input.json", HERE / "oracle.json"])
    labels, kb = load(HERE / "oracle.json"), load(ARTIFACTS[0])
    pairs = validate(rows, labels, kb)
    metrics, hits, marks = {}, {}, {}
    for name, output in predictions.items():
        metrics[name], hits[name], marks[name] = score(rows, labels, output, kb)
    change = delta(pairs, hits["V2"], hits["REVIEW"])
    result = {"status": "HOLD", "audit": audit_result, "comparison": change, "metrics": metrics}
    files = replay(rows, pairs, predictions, marks, change)
    files["results.json"] = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    return files


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--write", action="store_true")
    opts = cli.parse_args()
    for name, text in benchmark().items():
        path = HERE / name
        if opts.write:
            path.parent.mkdir(exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
        else:
            check(read(path) == text, name + " drift")
    print("240 pairs / 480 dialogues / HOLD")
