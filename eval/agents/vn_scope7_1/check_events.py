"""Run the public D01 exercises. Development fixtures, never a release gate."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
KB = ROOT / "docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag"
PIN = HERE / "event-lab.lock.json"
RESULT = HERE / "event-lab.json"


def verify():
    items = json.loads(PIN.read_text(encoding="utf8"))
    expected = {
        HERE / "event_lab.py",
        *(
            KB / (k + ".json")
            for k in (
                "events",
                "patterns",
                "lexicon",
                "classification",
                "event-evaluation",
            )
        ),
    }
    if {ROOT / p for p in items} != expected:
        raise ValueError("missing pinned file")
    for path, digest in items.items():
        if (
            hashlib.sha256(
                (ROOT / path).read_text(encoding="utf-8-sig").encode()
            ).hexdigest()
            != digest
        ):
            raise ValueError("D01 inputs changed")


def predict(inputs, *, review=False):
    if not inputs or any(set(item) != {"text", "origin"} for item in inputs):
        raise ValueError("no labels in inputs")
    engines = {False: "event_lab.py", True: "event_guard.py", "focus": "event_focus.py"}
    proc = subprocess.run(
        [
            sys.executable,
            "-I",
            "-S",
            "-X",
            "utf8",
            str(HERE / engines[review]),
        ],
        input="".join(json.dumps(record) + "\n" for record in inputs),
        text=True,
        check=True,
        capture_output=True,
        timeout=60,
        env={
            k: v
            for k, v in os.environ.items()
            if k.upper() in {"SYSTEMROOT", "PATH", "WINDIR", "TEMP", "TMP"}
        },
    )
    decoded = list(map(json.loads, proc.stdout.splitlines()))
    if len(decoded) != len(inputs):
        raise ValueError("missing event result")
    return decoded


def score(rows, options, *, review=False):
    predictions = predict([r["input"] for r in rows], review=review)
    tp = fp = fn = exact = multi = multi_exact = 0
    errors = []
    for row, out in zip(rows, predictions, strict=True):
        predicted = out["proposals"]
        if (
            len(predicted) != len(set(predicted))
            or not set(predicted) <= options
            or out != {"proposals": predicted, "auto_writes": 0, "provider_calls": 0}
        ):
            raise ValueError("unsafe output")
        want = set(row["expected"]["proposals"])
        got = set(predicted)
        tp += len(got & want)
        fp += len(got - want)
        fn += len(want - got)
        exact += int(got == want)
        if len(want) > 1:
            multi += 1
            multi_exact += int(got == want)
        if got != want:
            errors.append(
                {
                    "id": row["id"],
                    "missing": sorted(want - got),
                    "extra": sorted(got - want),
                }
            )

    def ratio(n, d):
        return round(n / d, 6) if d else None

    return {
        "n": len(rows),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": ratio(tp, tp + fp),
        "recall": ratio(tp, tp + fn),
        "f1": ratio(2 * tp, 2 * tp + fp + fn),
        "exact": exact,
        "multi": [multi_exact, multi],
        "misses": errors,
    }


def run(*, review=False):
    verify()

    def items(name):
        return json.loads((KB / (name + ".json")).read_text(encoding="utf8"))["items"]

    codes = {row["id"]: row["propose"] for row in items("events")}

    def row(key, text, expected):
        return {
            "id": key,
            "input": {"origin": "USER_SUPPLEMENT", "text": text},
            "expected": {"proposals": expected},
        }

    patterns = [
        row(
            p["id"] + "-" + kind,
            p[kind],
            [codes[p["event"]]] if kind == "positive" else [],
        )
        for p in items("patterns")
        for kind in ("positive", "counter")
    ]
    binary = [
        row(p["id"], p["text"], [codes[p["focus"]]] if p["label"] == "ASSERTED" else [])
        for p in items("classification")
    ]
    panel = items("event-evaluation")
    if (len(patterns), len(binary), len(panel)) != (24, 48, 18):
        raise ValueError("unexpected exercise size")
    results = {"scope": "DRAFT_CHIPS_ONLY", "auto_writes": 0, "provider_calls": 0}
    for key, data in [
        ("patterns", patterns),
        ("asserted_vs_other", binary),
        ("D01", panel),
    ]:
        results[key] = score(data, set(codes.values()), review=review)
    verify()
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    opt = parser.parse_args()
    report = run()
    if opt.write:
        with RESULT.open("x", encoding="utf8", newline="\n") as file:
            file.write(json.dumps(report, indent=2) + "\n")
    if json.loads(RESULT.read_text(encoding="utf8")) != report:
        raise ValueError("D01 exercise drift")
    print(report["D01"])
