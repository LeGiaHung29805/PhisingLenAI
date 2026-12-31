"""Bind the VN7 cohort after candidate freeze and reject any known normalized turn."""

import argparse
import hashlib
import json
import random
import re
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "vn_scope6_1"
Z = runpy.run_path(str(PREV / "seal.py"))
check, read, load, bind, ROOT, SLOTS = (
    Z[k] for k in ("check", "read", "load", "bind", "ROOT", "SLOTS")
)
KB = Z["Z"]["Z"]["Z"]["prev"]["bench"]["KB"] / "scope7"
SEED = 7012781


def verify(name):
    for path, expected in load(HERE / name).items():
        check(
            hashlib.sha256(read(ROOT / path).encode()).hexdigest() == expected,
            "file drift: " + path,
        )


def build(text):
    inputs, keys = Z["build"](text)
    rng = random.Random(SEED)
    mapping = {k["id"]: f"V{rng.getrandbits(32):08X}" for k in keys}
    check(len(set(mapping.values())) == len(keys), "duplicate id")
    for record in inputs + keys:
        record["id"] = mapping[record["id"]]
    rng.shuffle(inputs)
    return inputs, keys


def validate(inputs, gold):
    pairs, audit = Z["validate"](inputs, gold)
    fold = Z["Z"]["Z"]["Z"]["prev"]["bench"]["helpers"]()["E"]["fold"]
    older = {fold(t) for row in load(PREV / "input.json") for t in row["turns"]}

    def include(item):
        if isinstance(item, str):
            older.add(fold(item))
        elif isinstance(item, list):
            for part in item:
                include(part)
        elif isinstance(item, dict):
            for part in item.values():
                include(part)

    for path in (
        HERE / "speaker-dev.json",
        KB / "meaning.vi.json",
        KB / "clarify.vi.json",
    ):
        include(load(path))
    for path in (ROOT / "tests/unit/test_vn7_agent.py",):
        older.update(fold(line) for line in re.findall(r'"([^"\n]{10,})"', read(path)))
    probes = load(HERE / "speaker-dev.json")
    for flow in probes["flows"].values():
        for speaker, actor in probes["reported"]:
            include(speaker + " " + flow["update"].lower().replace("tôi", actor))
    check(
        {r["id"] for r in inputs}.isdisjoint(
            {r["id"] for r in load(PREV / "input.json")}
        ),
        "id collision",
    )
    originals = {fold(t) for row in inputs for t in row["turns"]}
    check(not originals & older, ("known case reused", sorted(originals & older)[:4]))

    def grams(text):
        words = text.split()
        return set(zip(words, words[1:], words[2:]))

    prior = [grams(text) for text in older if len(text.split()) >= 5]
    openings = {fold(r["turns"][0]) for r in inputs}
    audit["max_opening_vs_vn61_and_extra_dev"] = round(
        max(len(x & y) / len(x | y) for x in map(grams, openings) for y in prior), 4
    )
    audit["vn61_and_extra_exact_overlap"] = 0
    audit["members_per_family"] = 2
    medium = sum(len(a["expected"]) >= 4 for a, _ in pairs.values())
    check(medium >= 120, "insufficient multi-turn coverage")
    audit.update(at_least_four_turns=medium)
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
