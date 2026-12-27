"""Build a focused amendment/withdrawal challenge without loading an Agent."""

import argparse
import json
import random
import re
import runpy
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "vn_scope7"
Z = runpy.run_path(str(PREV / "seal.py"))
ROOT, read, load, bind, check = (
    Z[k] for k in ("ROOT", "read", "load", "bind", "check")
)
TOPICS = ("INVEST", "JOB", "RECOVERY")
SEED = 7129246


def fold(s):
    n = unicodedata.normalize("NFD", s.lower().replace("đ", "d"))
    return " ".join(
        re.findall("[a-z0-9]+", "".join(c for c in n if not unicodedata.combining(c)))
    )


def verify(name):
    saved = load(HERE / name)
    check(saved and saved == bind(ROOT / p for p in saved), "snapshot drift " + name)


def known():
    texts = set()

    def walk(x):
        if isinstance(x, str):
            texts.add(fold(x))
        elif isinstance(x, list):
            for value in x:
                walk(value)
        elif isinstance(x, dict):
            for value in x.values():
                walk(value)

    for fn in load(HERE / "freeze.json"):
        p = ROOT / fn
        if p.suffix == ".json" and p.name not in {
            "development.json",
            "results.json",
            "replies.json",
            "freeze.json",
            "data.lock.json",
        }:
            walk(load(p))
        if p.suffix == ".py" and p.name.startswith("test_"):
            for line in re.findall(r'"([^"\n]{10,})"', read(p)):
                walk(line)
    d = load(PREV / "speaker-dev.json")
    for flow in d["flows"].values():
        for speaker, actor in d["reported"]:
            walk(speaker + " " + flow["update"].lower().replace("tôi", actor))
    return texts


def decode(topic, raw):
    """A/B share the history. One changes a value, the other forgets that slot."""
    header, *parts = [s.strip() for s in raw.split("|")]
    check(len(parts) in (5, 6, 7) and all(parts), ("format", raw[:60]))
    check(bool(re.fullmatch(r"[NCSPT](?:[ab][cd]|[cd][ab])[01]", header)), header)
    style, first, second, which = header
    codes = dict(zip("abcd", Z["SLOTS"][topic].split(), strict=True))
    initial = sorted((first, second))
    old = initial[int(which)]
    kept = initial[1 - int(which)]
    update = dict(zip("abcd", "badc", strict=True))[old]

    def label(letters, mode="ANSWER"):
        return {
            "topic": topic,
            "mode": mode,
            "facts": [codes[k] for k in sorted(letters)],
        }

    before = [label(first), label(initial)]
    history = parts[:2]
    for step in parts[2:-3]:
        check(step[0] in "~+?", step)
        history.append(step[1:].strip())
        before.append(
            label(initial)
            if step[0] == "+"
            else label("", "OTHER" if step[0] == "~" else "CLARIFY")
        )
    corrected, withdrawn, question = parts[-3:]
    children = [
        (
            history + [corrected, question],
            before + [label(update + kept), label(update + kept)],
        ),
        (
            history + [withdrawn, question],
            before + [label(kept, "RETRACT"), label(kept)],
        ),
    ]
    return style, old, kept, first, children


def build(text):
    rng = random.Random(SEED)
    topic = None
    counts = Counter()
    design = Counter()
    rows = []
    keys = []
    unique = set()
    for line in text.splitlines():
        if not line.strip():
            continue
        if line.startswith("# "):
            topic = line[2:].strip()
            check(topic in TOPICS, topic)
            continue
        check(topic is not None, "missing topic")
        style, old, kept, first, children = decode(topic, line)
        design[topic, style, old, kept, first == old] += 1
        counts[topic] += 1
        family = f"{topic}-{counts[topic]:02}"
        if counts[topic] % 2 == 0:
            children.reverse()
        for texts, labels in children:
            ident = f"V{rng.getrandbits(32):08X}"
            check(
                ident not in unique and len(texts) == len(labels), "identity collision"
            )
            unique.add(ident)
            rows.append({"id": ident, "turns": texts})
            keys.append(
                {
                    "id": ident,
                    "family": family,
                    "group": topic,
                    "style": style,
                    "kind": "edit",
                    "expected": labels,
                }
            )
    check(counts == dict.fromkeys(TOPICS, 80), counts)
    check(len(design) == 240 and max(design.values()) == 1, "imbalanced edit design")
    rng.shuffle(rows)
    return rows, keys


def audit(rows, keys):
    verify("freeze.json")
    inputs = {r["id"]: r["turns"] for r in rows}
    pairs = defaultdict(list)
    openings = set()
    seen = set()
    others = 0
    lengths = Counter()
    for k in keys:
        pairs[k["family"]].append(k)
    for family, (left, right) in pairs.items():
        a, b = (inputs[s["id"]] for s in (left, right))
        check(
            a[:-2] == b[:-2] and a[-1] == b[-1] and fold(a[-2]) != fold(b[-2]), family
        )
        openings.add(fold(a[0]))
        lengths[str(len(a))] += 1
        others += sum(t["mode"] in {"OTHER", "CLARIFY"} for t in left["expected"][:-2])
        for t in a + [b[-2]]:
            n = fold(t)
            check(
                3 <= len(n.split()) <= 65
                and len(t) <= 500
                and not re.search(r"@|https?://|\d{6}", t),
                ("unsafe input", family, t),
            )
            check(n not in seen, ("repeated text", family, t))
            seen.add(n)
    check(len(openings) == len(pairs) == 240, "openings")
    check(
        lengths["5"] + lengths["6"] >= 90 and others >= 60,
        "need longer or untrusted contexts",
    )
    prior = known()
    check(not seen & prior, ("matched old text", sorted(seen & prior)[:10]))

    def grams(t):
        w = t.split()
        return set(zip(w, w[1:], w[2:]))

    index = defaultdict(set)
    for t in prior:
        for g in grams(t):
            index[g].add(t)
    best = 0.0
    for start in openings:
        a = grams(start)
        for t in set().union(*(index[g] for g in a)):
            b = grams(t)
            best = max(best, len(a & b) / len(a | b))
    return dict(pairs), {
        "groups": dict.fromkeys(TOPICS, 80),
        "unique_openings": len(openings),
        "unique_texts": len(seen),
        "turns": sum(len(x) for x in inputs.values()),
        "lengths": dict(sorted(lengths.items())),
        "shared_ambiguous_or_other_turns": others,
        "normalized_exact_overlap": 0,
        "max_prior_opening_trigram_jaccard": round(best, 4),
        "scenario_writer": "single simulated author after freeze",
        "independently_human_labeled": False,
    }


def run(write=False):
    verify("freeze.json")
    source = HERE / "edits.vi"
    rows, keys = build(read(source))
    _, report = audit(rows, keys)
    paths = [source]
    for filename, records in (("input.json", rows), ("oracle.json", keys)):
        dst = HERE / filename
        body = (
            "[\n  "
            + ",\n  ".join(
                json.dumps(r, ensure_ascii=False, separators=(",", ":"))
                for r in records
            )
            + "\n]\n"
        )
        if write:
            with dst.open("x", encoding="utf-8", newline="\n") as f:
                f.write(body)
        check(read(dst) == body, "source drift")
        paths.append(dst)
    manifest = bind(paths)
    if write:
        with (HERE / "data.lock.json").open("x", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(manifest, indent=2) + "\n")
    check(load(HERE / "data.lock.json") == manifest, "data drift")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    print(run(parser.parse_args().write))
