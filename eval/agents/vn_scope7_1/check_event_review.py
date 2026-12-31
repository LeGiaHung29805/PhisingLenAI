"""After D01 error review, compare one separate, unblinded diagnostic panel."""

import argparse
import hashlib
import json
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
C = runpy.run_path(str(HERE / "check_events.py"))
KB = C["KB"]
EXTRA = HERE / "event-review.vi"
LOCK = HERE / "event-guard.lock.json"
PIN = "d68f18bed7ab14152974b44eb83d7526fcf9b4c09502f0e50d9a9048bbcf1363"
RESULT = HERE / "event-review.json"


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def verify():
    C["verify"]()
    pins = read(LOCK)
    if {C["ROOT"] / p for p in pins} != {
        HERE / "event_guard.py",
        C["PIN"],
        KB / "scope7_1/event-guard.vi.json",
    }:
        raise ValueError("missing digest")
    for file, digest in [
        *((C["ROOT"] / path, h) for path, h in pins.items()),
        (EXTRA, PIN),
    ]:
        if (
            hashlib.sha256(file.read_text(encoding="utf8").encode()).hexdigest()
            != digest
        ):
            raise ValueError("review panel changed")


def cohort():
    events = {e["id"]: e["propose"] for e in read(KB / "events.json")["items"]}
    labels = {}
    rows = []
    for line in EXTRA.read_text(encoding="utf8").splitlines():
        if line in events and line not in labels:
            event = line
            labels[event] = ""
        else:
            sign, text = line.split(" ", 1)
            labels[event] += sign
            rows.append(
                {
                    "id": f"{event}-{len(labels[event])}",
                    "input": {"text": text, "origin": "USER_SUPPLEMENT"},
                    "expected": {"proposals": [events[event]] if sign == "+" else []},
                }
            )
    if labels != dict.fromkeys(events, "+-+-"):
        raise ValueError("four examples per event")
    seen = {r["input"]["text"].casefold() for r in rows}
    old = [r["input"]["text"] for r in read(KB / "event-evaluation.json")["items"]]
    old += [r["text"] for r in read(KB / "classification.json")["items"]]
    old += [
        r[k]
        for r in read(KB / "patterns.json")["items"]
        for k in ("positive", "counter")
    ]
    if len(seen) != 48 or seen.intersection(x.casefold() for x in old):
        raise ValueError("repeated text")
    return rows, set(events.values())


def run():
    verify()
    rows, options = cohort()
    initial = C["run"]()
    if initial != read(C["RESULT"]):
        raise ValueError("original D01 drift")
    report = {
        "scope": "POST_HOC_RULE_REVIEW",
        "independent_human_labels": False,
        "original": initial,
        "review": C["run"](review=True),
        "extra_48": {
            "original": C["score"](rows, options),
            "review": C["score"](rows, options, review=True),
        },
    }
    verify()
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    opt = parser.parse_args()
    report = run()
    if opt.write:
        with RESULT.open("x", encoding="utf8", newline="\n") as stream:
            stream.write(json.dumps(report, indent=2) + "\n")
    if read(RESULT) != report:
        raise ValueError("review changed")
    print(report["review"]["D01"])
    print(report["extra_48"])
