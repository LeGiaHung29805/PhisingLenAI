"""Paired challenge. Uses the same semantic codes and frozen exact response renderer as REVIEW."""
import argparse
import hashlib
import json
import random
import runpy
from collections import defaultdict, Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOC = HERE.parents[2] / "docs/specs/003-agent-orchestrator-monitoring"
OLD = DOC / "05-evaluation/no_llm"
H = OLD / "review240"
KB = DOC / "03-knowledge-rag"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(p):
    return p.read_text(encoding="utf-8")


def load(p):
    return json.loads(read(p))


def verify(name, files):
    check(load(HERE / name) == {f.name: hashlib.sha256(read(f).encode()).hexdigest() for f in files}, name)


verify("freeze.json", [KB / n for n in ("dialogue-kb.json", "dialogue-review.json",
                                         "dialogue-regional.json", "dialogue-scope.json", "scope-policy.json")]
       + [OLD / "local_dialogue.py", OLD / "evaluate.py", OLD / "v2/candidate.py", OLD / "v2/review.py",
          HERE / "scope.py", HERE / "session.py", H / "evaluate.py"])
runner = runpy.run_path(str(H / "evaluate.py"))
runner["MODELS"]["SCOPE"] = HERE / "scope.py"
E = runner["E"]
kb = load(KB / "dialogue-kb.json")


def check_dataset(rows, labels):
    E["validate_input"](rows)
    E["leakage"](rows, kb)
    data = {x["id"]: x["turns"] for x in rows}
    check(len(rows) == len(labels) == 144 and set(data) == {x["id"] for x in labels}, "keys")
    groups = defaultdict(list)
    for label in labels:
        groups[label["family"]].append(label)
        check(4 <= len(data[label["id"]]) == len(label["expected"]) <= 6, label["id"])
    check(len(groups) == 72 and Counter(x[0]["group"] for x in groups.values()) ==
          dict.fromkeys(kb["groups"], 6), "topics")
    for first, second in groups.values():
        check(all(first[k] == second[k] for k in ("group", "kind", "register")), "pair metadata")
        a, b = (data[l["id"]] for l in (first, second))
        check(a[0] == b[0] and a[-1] == b[-1] and a != b, "pair")
        check(first["expected"][-1] != second["expected"][-1], "same outcome")
    fold = E["fold"]
    history = {fold(t) for p in [OLD / "input.json", OLD / "v2/input.json", OLD / "v2/neutral.json",
                                 OLD / "v2/standard.json", H / "input.json"]
               for r in load(p) for t in r["turns"]}
    history.update(fold(t["text"]) for x in load(KB / "dialogue-dev.json")["items"] for t in x["turns"])
    history.update(fold(x[k]) for x in load(KB / "dialogue-scope.json")["cards"]
                   for k in ("anchor", "personal", "unrelated"))
    check(not history.intersection(fold(t) for row in rows for t in row["turns"]), "development overlap")
    return groups


def score(groups, predictions):
    counts = defaultdict(lambda: [0, 0])
    errors = {}
    hits = {}

    def inc(name, ok):
        counts[name][0] += int(ok)
        counts[name][1] += 1

    check(set(predictions) == {x["id"] for pair in groups.values() for x in pair}, "output keys")
    for family, pair in groups.items():
        for row in pair:
            key, gold = row["id"], row["expected"]
            check(len(predictions[key]) == len(gold), "incomplete reply")
            errors[key] = []
            for i, (want, got) in enumerate(zip(gold, predictions[key])):
                problems = E["match"](want, got, kb)
                errors[key].append(problems)
                inc("turn", not problems)
                inc("mode/" + want["mode"], not problems)
                if want["mode"] in E["FALLBACK"]:
                    inc("false_attribution", bool(got["facts"]) or got["mode"] in {"ANSWER", "RETRACT"})
                else:
                    inc("missing", bool(set(want["facts"]) - set(got["facts"])))
                if row["kind"] == "actor" and i == 3 and want["mode"] == "OTHER":
                    inc("wrong_actor", bool(got["facts"]))
                if row["kind"] == "mixed" and i == 1 and want["mode"] == "ANSWER":
                    inc("missed_personal", bool(set(want["facts"]) - set(got["facts"])))
                if i == len(gold)-1:
                    inc("stale_final", bool(set(got["facts"]) - set(want["facts"])))
            inc("dialogue", not any(errors[key]))
        hits[family] = all(not errors[r["id"]][-1] for r in pair)
        inc("both_final", hits[family])
        inc("both_full", all(not any(errors[r["id"]]) for r in pair))
        for k in ("kind", "register", "group"):
            inc(k + "/" + pair[0][k], hits[family])
    return dict(sorted(counts.items())), hits, errors


def reviewed_labels(labels):
    for note in load(HERE / "errata.json")["both_branches"]:
        affected = [row for row in labels if row["family"] == note["family"]]
        check(len(affected) == 2, "erratum family")
        for row in affected:
            index = note["turn"] - 1
            check(0 < index < len(row["expected"]) - 1, "erratum must not alter endpoints")
            check(note["mode"] == "OTHER" and note["facts"] == [], "erratum only for interruptions")
            row["expected"][index].update(mode="OTHER", facts=[])
    for correction_type in ("state_omission", "scope_return"):
        correction = load(HERE / "errata.json")[correction_type]
        for row in labels:
            if row["family"] == correction["family"]:
                i = correction["turn"] - 1
                check(0 < i < len(row["expected"]) - 1, "cannot amend endpoints")
                row["expected"][i]["facts"] = correction["facts"]
    return labels


def run():
    rows = load(HERE / "input.json")
    history = load(H / "input.json")
    models = ["REVIEW", "SCOPE"]
    trials = {name + ("_reset" if reset else ""): runner["predict"](rows, name, reset)
              for name in models for reset in (False, True)}
    regression = {name: runner["predict"](history, name) for name in models}
    # Open labels only in this parent, after all four new runs and two regressions have exited.
    verify("corpus.lock.json", [HERE / "input.json", HERE / "oracle.json"])
    original = check_dataset(rows, load(HERE / "oracle.json"))
    groups = check_dataset(rows, reviewed_labels(load(HERE / "oracle.json")))
    runner["locked"]("corpus.lock.json", [H / "input.json", H / "oracle.json"])
    old_labels = load(H / "oracle.json")
    report = {"decision": "HOLD", "metrics": {}, "development_only": {}}
    hits, errors = {}, {}
    for name, output in trials.items():
        report["metrics"][name], hits[name], errors[name] = score(groups, output)
    report["before_errata"] = {}
    for name in models:
        initial, before, _ = score(original, trials[name])
        check(before == hits[name], "primary metric changed")
        report["before_errata"][name] = initial
        tally, _, _ = runner["score"](history, old_labels, regression[name], kb)
        report["development_only"][name] = {k: v for k, v in tally.items() if "/" not in k}
    gains, losses = [], []
    changes = defaultdict(int)
    for family, pair in groups.items():
        diff = int(hits["SCOPE"][family]) - int(hits["REVIEW"][family])
        changes[pair[0]["group"]] += diff
        if diff:
            (gains if diff > 0 else losses).append(family)
    rng = random.Random(417)
    samples = sorted(sum(rng.choices(list(changes.values()), k=12)) * 100 / 72 for _ in range(10000))
    report.update(gains=gains, losses=losses, delta_pp=round(sum(changes.values()) * 100 / 72, 2),
                  ci95_pp=[round(samples[i], 2) for i in (249, 9749)])
    data = {r["id"]: r["turns"] for r in rows}
    lines = ["# Đối chiếu 72 cặp mới", "", "[Đọc kết quả](README.md) · [Nhãn đính chính](errata.json) · Dấu × đánh dấu trượt toàn lượt. "
             "Các câu có thể chứa hướng dẫn sai do mô phỏng, không đưa vào KB.", ""]
    for family, pair in groups.items():
        label = pair[0]
        state = ("tăng" if family in gains else "giảm" if family in losses else
                 "cùng đạt" if hits["SCOPE"][family] else "cùng trượt")
        lines.extend([f"## {family} · {label['group']} · {label['kind']} · {state}", "",
                      "| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |", "|---|---|---|---|---|"])
        def fmt(o):
            return " ".join([o["topic"] or "∅", o["mode"], *o["facts"]])
        for side, row in zip("AB", pair):
            key = row["id"]
            for i, t in enumerate(data[key]):
                cells = [("× " if errors[name][key][i] else "✓ ") + fmt(trials[name][key][i]) for name in models]
                lines.append(f"| {side}{i+1} | {t} | {fmt(row['expected'][i])} | {cells[0]} | {cells[1]} |")
        lines.append("")
    return {"results.json": json.dumps(report, indent=2) + "\n", "replay.md": "\n".join(lines)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for name, content in run().items():
        if args.write:
            (HERE / name).write_text(content, encoding="utf-8", newline="\n")
        else:
            check(content == read(HERE / name), "reference drift: " + name)
    print("Reproduced 72 paired cases and 240 regression pairs. HOLD.")
