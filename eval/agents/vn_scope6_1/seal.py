"""Bind the VN6.1 cohort after candidate freeze and reject any known normalized turn."""

import argparse
import hashlib
import json
import random
import re
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "vn_scope6"
Z = runpy.run_path(str(PREV / "seal.py"))
check, read, load, bind, ROOT, SLOTS = (
    Z[k] for k in ("check", "read", "load", "bind", "ROOT", "SLOTS")
)
KB = Z["Z"]["Z"]["prev"]["bench"]["KB"] / "scope6_1"
SEED = 6112737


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
    fold = Z["Z"]["Z"]["prev"]["bench"]["helpers"]()["E"]["fold"]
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

    for path in [
        HERE / "conversation-dev.json",
        HERE / "attribution-dev.json",
        KB / "predicate-support.json",
    ]:
        include(load(path))
    for path in (ROOT / "tests/unit/test_vn61_agent.py",):
        older.update(fold(s) for s in re.findall(r'"([^"\n]{10,})"', read(path)))
    for key, pair in pairs.items():
        if pair[0]["kind"] != "edit":
            continue
        changes = []
        for member in pair:
            g = member["expected"]
            basis = next(x for x in reversed(g[:-2]) if x["mode"] == "ANSWER")
            prev = set(basis["facts"])
            after = set(g[-2]["facts"])
            action = g[-2]["mode"]
            changes.append(action)
            check(
                len(prev) == 2 and len(prev & after) == 1,
                "edit must keep a confirmed value " + key,
            )
            check(
                len(after) == (1 if action == "RETRACT" else 2),
                "edit cardinality " + key,
            )
            check(
                after == set(g[-1]["facts"]) and g[-1]["mode"] == "ANSWER",
                "changed reminder " + key,
            )
        check(
            sorted(changes) == ["ANSWER", "RETRACT"], "correction vs withdrawal " + key
        )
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
    audit["max_opening_vs_vn6_and_extra_dev"] = round(
        max(len(x & y) / len(x | y) for x in map(grams, openings) for y in prior), 4
    )
    audit["vn6_and_extra_exact_overlap"] = 0
    audit["members_per_family"] = 2
    long_pairs = [a for a, _ in pairs.values() if len(a["expected"]) >= 5]
    n_focus = sum(a["group"] in {"JOB", "RECOVERY", "INVEST"} for a in long_pairs)
    check(len(long_pairs) >= 60 and n_focus >= 18, "too few long conversations")
    audit.update(long_pairs=len(long_pairs), long_priority_pairs=n_focus)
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
