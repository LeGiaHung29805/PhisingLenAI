"""Compile handwritten contrast pairs without running either predictor."""

import argparse
import hashlib
import json
import random
import re
import runpy
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
V4 = HERE.parent / "vn_scope4"
prev = runpy.run_path(str(V4 / "seal.py"))
check = prev["check"]
read = prev["bench"]["read"]
load = prev["bench"]["load"]
SLOTS = prev["SLOTS"]
STYLES = "NCSPT"
AXES = ("language", "actor", "doubt", "edit", "scope")


def verify(name):
    locked = load(HERE / name)
    for path, expected in locked.items():
        check(hashlib.sha256(read(ROOT / path).encode()).hexdigest() == expected, "changed: " + path)


def bind(files):
    names = sorted(Path(p).resolve().relative_to(ROOT).as_posix() for p in files)
    return {name: hashlib.sha256(read(ROOT / name).encode()).hexdigest() for name in names}


def build(raw):
    labels, inputs = [], []
    rng = random.Random(50127)
    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    check(len(lines) == 240, "240 rows required")
    seen = Counter()
    for line in lines:
        group, kind, style, *common, left, right, last = [p.strip() for p in line.split("|")]
        check(group in SLOTS and kind in AXES and style in STYLES and len(style) == 1, "metadata")
        seen[group] += 1
        family = group + "-" + str(seen[group]).zfill(2)
        check(1 <= len(common) <= 4 and "=" not in last and len(last) >= 10, family)
        prefix = [prev["parse"](group, entry) for entry in common]
        check(prefix[0][1]["mode"] == "ANSWER", family + " opening")
        ends = [prev["parse"](group, tail) for tail in (left, right)]
        modes = {end[1]["mode"] for end in ends}
        if kind in ("actor", "doubt"):
            check(modes == {"ANSWER", "OTHER" if kind == "actor" else "CLARIFY"}, family)
        if kind == "language":
            check(modes == {"ANSWER"}, family)
        if kind == "edit":
            check(len(common) > 1 and modes <= {"ANSWER", "RETRACT"}, family)
        if kind == "scope":
            check(len(common) > 1 and modes == {"ANSWER"}, family)
        for end in ends:
            steps = prefix + [end]
            current = None
            for text, label in steps:
                check(not re.search(r"https?://|@|[0-9]|<|>|^[-=+]", text), "synthetic text only " + family)
                if label["mode"] == "OTHER":
                    continue
                if label["mode"] == "RETRACT":
                    check(
                        current
                        and set(label["facts"]) < set(current["facts"])
                        and len(label["facts"]) + 1 == len(current["facts"]),
                        "withdrawal " + family,
                    )
                current = label
            final = dict(current)
            if final["mode"] == "RETRACT":
                final["mode"] = "ANSWER"
            key = f"V{rng.getrandbits(32):08X}"
            labels.append(
                {
                    "id": key,
                    "family": family,
                    "group": group,
                    "style": style,
                    "kind": kind,
                    "expected": [g for _, g in steps] + [final],
                }
            )
            inputs.append({"id": key, "turns": [t for t, _ in steps] + [last]})
    rng.shuffle(inputs)
    return inputs, labels


def validate(rows, gold):
    bench = prev["bench"]
    e = bench["helpers"]()["E"]
    kb = load(bench["KB"] / "dialogue-kb.json")
    pairs, audit = bench["legacy"]["validate"](rows, gold, e, kb)
    fold = e["fold"]
    older = {
        fold(t)
        for path in (V4 / "input.json", HERE.parent / "vn_scope3/input.json")
        for row in load(path)
        for t in row["turns"]
    }
    pilot = runpy.run_path(str(HERE.parent / "gemini_pilot/synthetic.py"))
    older.update(fold(t) for r in pilot["ROWS"] for t in r[1:])
    older.update(map(fold, pilot["NEGATIVES"]))
    folder = bench["KB"] / "scope5"
    for c in load(folder / "cards.json")["cards"]:
        older.update(map(fold, [c["text"], *c["phrases"], c["question"], c["guard"]]))
    profiles = load(folder / "queries.json")
    for q in profiles["profiles"] + profiles["controls"]:
        older.add(fold(q["text"]))
        older.update(map(fold, q.get("aliases", [])))
    for phrases in load(folder / "bindings.json").values():
        older.update(map(fold, phrases))
    tests = read(ROOT / "tests/unit/test_vn5_hybrid.py")
    older.update(fold(s) for s in re.findall(r'"([^"\n]{12,})"', tests))
    by_id = {r["id"]: r["turns"] for r in rows}
    texts = {fold(t) for r in rows for t in r["turns"]}
    check(not texts & older, ("prior/KB overlap", sorted(texts & older)[:10]))
    check(
        Counter((a["group"], a["style"]) for a, b in pairs.values())
        == {(g, s): 4 for g in SLOTS for s in STYLES},
        "style balance",
    )
    check(len(pairs) == 240, "missing pair")
    unique = {}
    openings = []
    for key, (a, b) in pairs.items():
        left, right = by_id[a["id"]], by_id[b["id"]]
        check(
            left[:-2] == right[:-2] and left[-1] == right[-1] and fold(left[-2]) != fold(right[-2]),
            "single intervention " + key,
        )
        check(a["expected"][:-2] == b["expected"][:-2], "shared oracle " + key)
        for text in left + [right[-2]]:
            check(not re.search(r"https?://|@|[0-9]|<|>|^[-=+]", text), "private token " + key)
            f = fold(text)
            check(f not in unique, ("duplicate", text, key, unique.get(f)))
            unique[f] = key
        openings.append(fold(left[0]))

    def grams(t):
        s = t.split()
        return set(zip(s, s[1:], s[2:]))

    prior = [grams(s) for s in older if len(s.split()) >= 5]
    prior_max = max(len(g & h) / len(g | h) for g in map(grams, openings) for h in prior)
    audit.update(
        max_opening_vs_vn3_vn4_kb=round(prior_max, 4),
        unique_families=len(pairs),
        turns=sum(len(r["turns"]) for r in rows),
        independently_human_labeled=False,
        scenario_writer="single simulated author after candidate freeze",
    )
    return pairs, audit


def run(write=False):
    verify("freeze.json")
    rows, labels = build(read(HERE / "cases.vi"))
    _, audit = validate(rows, labels)
    files = [HERE / "cases.vi"]
    for name, values in (("input.json", rows), ("oracle.json", labels)):
        text = (
            "[\n  "
            + ",\n  ".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in values)
            + "\n]\n"
        )
        path = HERE / name
        if write:
            with path.open("x", encoding="utf8", newline="\n") as out:
                out.write(text)
        check(read(path) == text, "compiled data drift")
        files.append(path)
    hashes = bind(files)
    if write:
        with (HERE / "data.lock.json").open("x", encoding="utf8", newline="\n") as out:
            out.write(json.dumps(hashes, indent=2) + "\n")
    check(load(HERE / "data.lock.json") == hashes, "data lock drift")
    return audit


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    print(run(parser.parse_args().write))
