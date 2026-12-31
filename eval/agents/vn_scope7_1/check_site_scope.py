"""Separate revised public scores from the 36 post-lock priority utterances."""

import argparse
import hashlib
import json
import runpy
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = runpy.run_path(str(HERE / "check_site_review.py"))
CHECK, LAB, require = REVIEW["CHECK"], REVIEW["LAB"], REVIEW["require"]
LOCK = HERE / "site-scope.lock.json"
PANEL = HERE / "site-priority.vi"
TARGET = HERE / "site-scope.json"


def verify():
    REVIEW["verify"]()
    files = {
        LOCK: "a075032551adeaec8e11d196deccffafb60a77bfa36c504e2c8c0b17b8c92159",
        PANEL: "cfdee0bc2be7a93f33f62fa17bfd61ce21a4dc083bbf493794f44ae3e41b9693",
    }
    for path, digest in files.items():
        require(
            hashlib.sha256(path.read_text(encoding="utf8").encode()).hexdigest()
            == digest,
            "panel drift",
        )
    for rel, digest in LAB["read"](LOCK).items():
        raw = (CHECK["ROOT"] / rel).read_text(encoding="utf8").encode()
        require(hashlib.sha256(raw).hexdigest() == digest, "scope version drift")


def priority(bank, extra):
    source = LAB["read"](CHECK["EVAL"] / "vi-site-inputs.json")["items"] + extra
    previous = {LAB["normalize"](r["text"]) for r in source}
    rows, oracle = [], {}
    signs = Counter()
    scenes = Counter()
    for line in PANEL.read_text(encoding="utf8").splitlines():
        key, text = line.split("|")
        if key in ("JOB", "RECOVERY", "INVEST"):
            group, scene = key, text
            scenes[group] += 1
            continue
        codes = [] if key == "-" else [key]
        frame = LAB["render"](bank, group, codes, **CHECK["PERMIT"])
        require(len(frame) == len(codes), "invalid intent")
        value = LAB["normalize"](text)
        require(value and value not in previous, "repeated utterance")
        previous.add(value)
        uid = f"P{len(rows) + 1:02d}"
        category = "POSITIVE" if codes else "NEGATIVE"
        signs[group, scene, category] += 1
        rows.append({"id": uid, "scene": scene, "text": text})
        oracle[uid] = {
            "group": group,
            "type": category,
            "propose": codes,
            "after_confirm": [item[0] for item in frame],
        }
    require(
        len(rows) == 36
        and len(scenes) == 3
        and set(scenes.values()) == {2}
        and len(signs) == 12
        and set(signs.values()) == {3},
        "unbalanced panel",
    )
    return rows, oracle


def run():
    verify()
    bank = LAB["compile_bank"]()
    more, labels = REVIEW["extra"](bank)
    data, truth = priority(bank, more)
    report = CHECK["run"](scope=True)
    report["scope"] = "LOCAL_SITE_PURPOSE_AFTER_REVIEW"
    for key, rows, expected, modes in [
        ("development_48", more, labels, ["scope"]),
        ("post_lock_36", data, truth, ["lexicon", "expanded", "review", "scope"]),
    ]:
        report[key] = {}
        requests = [{"scene": r["scene"], "text": r["text"]} for r in rows]
        for name in modes:
            report[key][name] = CHECK["score"](
                rows, expected, CHECK["predict"](requests, name), bank, LAB["render"]
            )
    verify()
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    result = run()
    if args.write:
        with TARGET.open("x", encoding="utf8", newline="\n") as stream:
            stream.write(json.dumps(result, indent=2) + "\n")
    require(result == LAB["read"](TARGET), "scope report mismatch")
    for section in ["tests", "development_48", "post_lock_36"]:
        for name, row in result[section].items():
            print(section, name, row["metrics"]["ALL"])
    print(result["edits"])
