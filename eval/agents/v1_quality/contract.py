"""Fail closed on any change to the benchmark. Candidate code is fingerprinted separately."""

import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from eval.agents.vn_scope8.rubric import CHECKS, TOPICS

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = HERE.parent / "vn_scope82"
OVERLAY = ROOT / "v1/overlay/src/phisinglenai/agents"
SRC = ROOT / "src/phisinglenai/agents"
STYLE = {"N": "Bắc", "C": "Trung", "S": "Nam", "P": "Phổ thông", "T": "Gõ tắt"}
LOCKED = [
    OLD / "input.json",
    OLD / "labels.json",
    OLD / "oracle.json",
    HERE.parent / "vn_scope8/rubric.py",
    *[
        HERE / name
        for name in (
            "dialogs.json",
            "expectations.json",
            "anchors.json",
            "protocol.md",
            "contract.py",
            "measure.py",
            "__main__.py",
        )
    ],
]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, "Duplicate JSON key")
        result[k] = v
    return result


def read(path):
    return json.loads(path.read_text(encoding="utf8"), object_pairs_hook=unique)


def hash_file(path):
    return hashlib.sha256(path.read_text(encoding="utf8").encode()).hexdigest()


def hashes(paths):
    return {p.relative_to(ROOT).as_posix(): hash_file(p) for p in sorted(paths)}


def candidate():
    paths = [p for p in SRC.rglob("*") if p.suffix in {".json", ".py"}]
    paths.extend(
        OVERLAY / name
        for name in (
            "local_input.py",
            "guided.py",
            "reference_review.py",
            "v1_decisions.json",
            "v1_review.json",
        )
    )
    return hashes(paths)


def slot(topic, code):
    for i, group in enumerate(TOPICS[topic]):
        if code in group:
            return i
    raise ValueError("Code not in declared topic")


def transition(topic, heads, deltas):
    """Independent reference transition. A tombstone participates in question suppression."""
    changed = dict(heads)
    touched = set()
    for token in deltas:
        code = token.removeprefix("-")
        i = slot(topic, code)
        require(i not in touched, "Two updates for one slot")
        touched.add(i)
        if token.startswith("-"):
            require(heads.get(i) == code, "Withdrawal without matching prior fact")
            changed[i] = None
        else:
            require(heads.get(i) != code, "Duplicate assertion")
            changed[i] = code
    return changed


def validate_archive(rows, labels):
    require(
        len(rows) == len(labels) == 480 and {r["id"] for r in rows} == labels.keys(),
        "Incomplete legacy benchmark",
    )
    pairs = defaultdict(list)
    for r in rows:
        y = labels[r["id"]]
        require(
            set(r) == {"id", "turns"} and 5 <= len(r["turns"]) <= 8,
            "Legacy input schema",
        )
        a, b = y["old"], y["keep"]
        topic = y["topic"]
        i = slot(topic, a)
        require(i != slot(topic, b) and y["target"] == i, "Inconsistent targets")
        expected = {b}
        if y["branch"] == "edit":
            expected.update(set(TOPICS[topic][i]) - {a})
        require(
            sorted(expected) == sorted(y["facts"]) and y["style"] in STYLE,
            "Bad legacy labels",
        )
        pairs[y["family"]].append((r["turns"], y))
    require(len(pairs) == 240, "Missing family")
    for pair in pairs.values():
        require(len(pair) == 2, "Unpaired conversation")
        (a, x), (b, y) = pair
        require(
            {x["branch"], y["branch"]} == {"withdraw", "edit"}
            and all(x[k] == y[k] for k in ("topic", "style", "old", "keep", "target"))
            and a[:-2] == b[:-2]
            and a[-1] == b[-1]
            and a[-2] != b[-2],
            "Broken contrast",
        )


def validate_guided(rows, labels):
    require(len(rows) == 72 and rows.keys() == labels.keys(), "Incomplete guided set")
    require(
        Counter(r["topic"] for r in rows.values()) == {k: 24 for k in TOPICS},
        "Topic count",
    )
    for key, row in rows.items():
        require(
            re.fullmatch(r"[JIR](?:0[1-9]|1[0-2])[ab]", key) is not None,
            "Unexpected id",
        )
        require(
            set(row) == {"topic", "confirmed", "turns"},
            "Prompt includes non-input data",
        )
        topic = row["topic"]
        y = labels[key]
        require(
            topic[0] == key[0] and y["voice"] in STYLE.values(), "Bad topic or style"
        )
        require(len(row["turns"]) == len(y["deltas"]) == 2, "Missing check point")
        require(len(row["confirmed"]) in (1, 2), "Bad initial facts")
        heads = transition(topic, {}, row["confirmed"])
        for msg, expected in zip(row["turns"], y["deltas"], strict=True):
            require(
                set(msg) == {"message", "accept"}
                and type(msg["accept"]) is bool
                and isinstance(msg["message"], str)
                and 0 < len(msg["message"]) <= 500,
                "Bad turn",
            )
            after = transition(topic, heads, expected)
            if msg["accept"]:
                heads = after
        other = key[:-1] + "b"
        if key.endswith("a"):
            right = rows[other]
            require(
                right["topic"] == topic
                and right["confirmed"] == row["confirmed"]
                and right["turns"][0]["message"] != row["turns"][0]["message"]
                and right["turns"][0]["accept"] == row["turns"][0]["accept"]
                and right["turns"][1] == row["turns"][1]
                and labels[other]["deltas"][0] != y["deltas"][0],
                "Bad contrast",
            )


def validate():
    lock = read(HERE / "benchmark.lock.json")
    require(
        lock == hashes(LOCKED), "Benchmark drift. Do not relabel a measured edition."
    )
    rows, labels = read(OLD / "input.json"), read(OLD / "labels.json")
    dialogs, goals = read(HERE / "dialogs.json"), read(HERE / "expectations.json")
    validate_archive(rows, labels)
    validate_guided(dialogs, goals)
    anchors = read(HERE / "anchors.json")
    require(
        anchors.keys() == {f"{c}.{k}" for c, d in CHECKS.items() for k in d}
        and len(anchors) == 24
        and sum(len(x["spans"]) for x in anchors.values()) == 32,
        "Incomplete locator ledger",
    )
    return rows, labels, dialogs, goals, anchors
