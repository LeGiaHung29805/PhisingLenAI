"""Reuse the locked VN5 format and add freshness checks for the next cohort."""

import argparse
import hashlib
import json
import random
import re
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "vn_scope5"
Z = runpy.run_path(str(PREV / "seal.py"))
check, read, load, bind, ROOT, SLOTS = (
    Z[k] for k in ("check", "read", "load", "bind", "ROOT", "SLOTS")
)
KB = Z["prev"]["bench"]["KB"] / "scope5_1"
SEED = 5102712


def verify(name):
    for path, expected in load(HERE / name).items():
        check(
            hashlib.sha256(read(ROOT / path).encode()).hexdigest() == expected,
            "file drift: " + path,
        )


def build(text):
    inputs, keys = Z["build"](text)
    rng = random.Random(SEED)
    mapping = {k["id"]: f"R{rng.getrandbits(48):012X}" for k in keys}
    check(len(set(mapping.values())) == len(keys), "duplicate id")
    for record in inputs + keys:
        record["id"] = mapping[record["id"]]
    rng.shuffle(inputs)
    return inputs, keys


def validate(inputs, gold):
    pairs, audit = Z["validate"](inputs, gold)
    fold = Z["prev"]["bench"]["helpers"]()["E"]["fold"]
    older = {fold(t) for row in load(PREV / "input.json") for t in row["turns"]}
    for group in load(HERE / "challenge-dev.json").values():
        older.add(fold(group["start"]))
        older.update(fold(item["turn"]) for item in group["checks"])
    for doc in load(KB / "hints.json")["signals"].values():
        older.update(map(fold, doc["phrases"] + [doc["condition"]]))
    bank = load(KB / "question-bank.json")
    older.update(map(fold, bank["confirmed_prefix"].values()))
    older.update(
        fold(text) for rows in bank["prompts"].values() for row in rows for text in row
    )
    older.update(
        fold(s)
        for s in re.findall(
            r'"([^"\n]{10,})"', read(ROOT / "tests/unit/test_vn51_agent.py")
        )
    )
    originals = {fold(t) for row in inputs for t in row["turns"]}
    check(not originals & older, ("known case reused", sorted(originals & older)[:4]))

    def grams(text):
        words = text.split()
        return set(zip(words, words[1:], words[2:]))

    prior = [grams(text) for text in older if len(text.split()) >= 5]
    openings = {fold(r["turns"][0]) for r in inputs}
    audit["max_opening_vs_vn5_and_extra_dev"] = round(
        max(len(x & y) / len(x | y) for x in map(grams, openings) for y in prior), 4
    )
    audit["vn5_and_extra_exact_overlap"] = 0
    audit["members_per_family"] = 2
    return pairs, audit


def run(write=False):
    verify("freeze.json")
    rows, keys = build(read(HERE / "cases.vi"))
    _, audit = validate(rows, keys)
    paths = [HERE / "cases.vi"]
    for filename, values in (("input.json", rows), ("oracle.json", keys)):
        text = (
            "[\n  "
            + ",\n  ".join(
                json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in values
            )
            + "\n]\n"
        )
        path = HERE / filename
        if write:
            with path.open("x", encoding="utf8", newline="\n") as fh:
                fh.write(text)
        check(read(path) == text, "handwritten data drift")
        paths.append(path)
    expected = bind(paths)
    if write:
        with (HERE / "data.lock.json").open("x", encoding="utf8", newline="\n") as fh:
            fh.write(json.dumps(expected, indent=2) + "\n")
    check(load(HERE / "data.lock.json") == expected, "locked data drift")
    return audit


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    print(run(parser.parse_args().write))
