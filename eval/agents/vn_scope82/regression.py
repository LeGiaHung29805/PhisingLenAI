"""Development data only. Derive the failures by replay instead of selecting known IDs."""

import argparse
import json
from collections import Counter
from pathlib import Path

from runner import BASE, PREVIOUS, digest, index, predict

# isort: split

from measure import grade, grounded, oracle
from score import check


def read_set(folder, path, lock):
    pins = json.loads((folder / lock).read_text(encoding="utf8"))
    wanted = next(value for k, value in pins.items() if Path(k).name == path)
    text = (folder / path).read_text(encoding="utf8")
    check(digest(text) == wanted, "prior data changed")
    return json.loads(text)


def regression(ref, lite):
    idx = index(ref)
    evidence, _ = oracle(ref)
    changes = []
    results = {}
    for name, folder, oracle_file, pin in [
        ("vn81", BASE.parent / "vn_scope81", "labels.json", "data.lock.json"),
        ("vn8", PREVIOUS, "labels.json", "data.lock.json"),
        ("lite240", lite, "labels.json", "lock.json"),
        ("vn71", ref / "eval/agents/vn_scope7_1", "oracle.json", "data.lock.json"),
    ]:
        labels = read_set(folder, oracle_file, pin)
        if name == "vn71":
            labels = {x["id"]: x["expected"][-1] for x in labels}
        counts = Counter()
        for x in read_set(folder, "input.json", pin):
            y = labels[x["id"]]
            before, after = [predict(x["turns"], idx, prior=p) for p in (True, False)]
            good = []
            for arm in (before, after):
                last = arm["outputs"][-1]
                good.append(
                    last["facts"] == sorted(y["facts"])
                    and last["topic"] == y["topic"]
                    and last["mode"] == y.get("mode", "ANSWER")
                )
            counts.update(
                n=1,
                old=int(good[0]),
                new=int(good[1]),
                gains=int(good[1] and not good[0]),
                losses=int(good[0] and not good[1]),
            )
            if name != "vn81":
                continue
            for pos, o in enumerate(after["outputs"]):
                report = grade(y, o, pos)
                counts["joint"] += int(report["joint"])
                counts["stale"] += int(report["stale"])
                counts["source_errors"] += grounded(y, o, evidence)["wrong_source"]
            if grade(y, before["outputs"][1], 1)["joint"]:
                continue
            events = [
                f"{i + 1} {a} → {b} ({c})"
                for i, (a, b, c) in enumerate(
                    zip(before["ops"], after["ops"], after["reasons"], strict=True)
                )
                if a != b
            ]
            changes.append(
                {
                    "id": x["id"],
                    "case": y["family"],
                    "branch": y["branch"],
                    "changes": events,
                    "required": y["facts"],
                    "old_mode": before["outputs"][1]["mode"],
                    "topic": y["topic"],
                    "question": before["outputs"][1]["reply"],
                    "final": after["outputs"][1]["facts"],
                    "passed": all(grade(y, a, i)["joint"] for i, a in enumerate(after["outputs"])),
                }
            )
        results[name] = dict(counts)
    results["cases"] = sorted(changes, key=lambda x: (x["case"], x["branch"]))
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--ref", type=Path, required=True)
    p.add_argument("--lite", type=Path, required=True)
    args = p.parse_args()
    stats = regression(args.ref, args.lite)
    print({k: v for k, v in stats.items() if k != "cases"}, len(stats["cases"]))
    (BASE / "development.json").write_text(
        json.dumps(stats, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf8",
        newline="\n",
    )
