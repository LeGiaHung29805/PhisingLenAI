"""Exploratory raw dense retrieval calibration. No modification to frozen agents.

Only the older VN4, 5, 5.1 openings choose a threshold. For every provider the
literal 0.68 behavior is checked against the stock index first. Scores are for
the raw opening before dialogue rules and do not represent Agent accuracy.
"""

import argparse
import json
import math
import runpy
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEV = ("vn_scope4", "vn_scope5", "vn_scope5_1")
CHECK = ("vn_scope6", "vn_scope6_1", "vn_scope7")
FOCUSED = ("vn_scope7_1",)
TARGET = HERE / "profile-calibration.json"
BASELINE = 0.68


def openings(dirs, seen, fold, priority):
    rows = []
    for name in dirs:
        folder = HERE.parent / name
        data = json.loads((folder / "input.json").read_text(encoding="utf8"))
        labels = json.loads((folder / "oracle.json").read_text(encoding="utf8"))
        starts = {row["id"]: row["turns"][0] for row in data}
        groups = defaultdict(list)
        for row in labels:
            groups[row["family"]].append(row)
        if len(groups) != 240 or len(starts) != 480:
            raise ValueError("group count")
        for left, right in groups.values():
            text = starts[left["id"]]
            if (
                text != starts[right["id"]]
                or left["expected"][0] != right["expected"][0]
            ):
                raise ValueError("pair mismatch")
            normalized = fold(text)
            if not normalized or normalized in seen:
                raise ValueError("duplicate opening")
            seen.add(normalized)
            expected = left["expected"][0]
            keys = frozenset(expected["facts"])
            actual = left["group"] in priority
            if actual and not keys:
                raise ValueError("missing positive label")
            rows.append((text, keys if actual else frozenset()))
    return rows


def rank(index, text):
    weights = index._project(text)
    total = sum(weights.values())
    scores = {}
    if total:
        for key in index.topic:
            scores[key] = (
                math.fsum(index.matrix[q][key] * w for q, w in weights.items()) / total
            )
    best = sorted(scores.items(), key=lambda item: (-item[1], item[0]))[:5]
    expected = tuple(code for code, value in best if value >= BASELINE)
    if index.rank(text, strategy="dense").codes != expected:
        raise ValueError("reference dense rank drift")
    return best


def summary(candidates, threshold, focus):
    n = neg = top = hit = outside = emitted = 0
    for best, truth in candidates:
        choices = [code for code, value in best if value >= threshold]
        emitted += bool(choices)
        if truth:
            if not truth <= focus:
                raise ValueError("unknown labeled document")
            n += 1
            top += int(bool(choices) and choices[0] in truth)
            hit += bool(truth.intersection(choices))
        else:
            neg += 1
            outside += bool(focus.intersection(choices))
    if not n:
        raise ValueError("no positive openings")
    return {
        "floor": threshold,
        "positives": n,
        "controls": neg,
        "top1": top,
        "hit5": hit,
        "controls_with_priority": outside,
        "with_result": emitted,
        "balanced": round((hit / n + 1 - outside / neg) / 2, 6) if neg else None,
    }


def choose(development, focus):
    # Prioritize equal weight for hit@5 and no priority intrusion on controls.
    # Integer comparisons avoid floating ties. More correct first results,
    # then fewer intrusions and finally the stricter cutoff, break exact ties.
    grid = [summary(development, i / 100, focus) for i in range(101)]

    def key(s):
        n, m = s["positives"], s["controls"]
        if not m:
            raise ValueError("control openings required")
        return (
            s["hit5"] * m - s["controls_with_priority"] * n,
            s["top1"],
            -s["controls_with_priority"],
            s["floor"],
        )

    return max(grid, key=key)


def run():
    c = runpy.run_path(str(HERE / "compare.py"))
    for f in ("freeze.json", "data.lock.json"):
        c["SEAL"]["verify"](f)
    agent = runpy.run_path(str(HERE / "agent.py"))
    audit = runpy.run_path(str(HERE / "provider_audit.py"))
    focus = c["M"]["FOCUS_CODES"]
    fold = agent["M"]["BASE"]["engine"]["fold"]
    seen = set()

    def batch(names):
        return openings(names, seen, fold, c["TOPICS"])

    development = batch(DEV)
    indices = {key: audit["select"](agent, key) for key in ("google", "local")}
    dev_scores = {
        name: [(rank(index, text), codes) for text, codes in development]
        for name, index in indices.items()
    }
    selected = {key: choose(rows, focus) for key, rows in dev_scores.items()}
    # No access to either comparison cohort from threshold selection.
    extra = {"older_replay": batch(CHECK), "focused_replay": batch(FOCUSED)}
    results = {}
    for name, index in indices.items():
        floor = selected[name]["floor"]
        groups = {"development": dev_scores[name]}
        for key, rows in extra.items():
            groups[key] = [(rank(index, text), codes) for text, codes in rows]
        results[name] = {
            k: {
                "stock": summary(rows, BASELINE, focus),
                "exploratory": summary(rows, floor, focus),
            }
            for k, rows in groups.items()
        }
    return {
        "scope": "POST_HOC_RAW_OPENINGS_ONLY",
        "development": list(DEV),
        "older_replay": list(CHECK),
        "focused_replay": list(FOCUSED),
        "distinct_openings": len(seen),
        "providers": results,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    report = run()
    if parser.parse_args().write:
        with TARGET.open("x", encoding="utf8", newline="\n") as f:
            f.write(json.dumps(report, indent=2) + "\n")
    if json.loads(TARGET.read_text(encoding="utf8")) != report:
        raise ValueError("calibration drift")
    print("Openings", report["distinct_openings"])
    for provider, sets in report["providers"].items():
        for name, pair in sets.items():
            print(
                provider,
                name,
                [
                    (
                        v["floor"],
                        v["top1"],
                        v["hit5"],
                        v["controls_with_priority"],
                        v["balanced"],
                    )
                    for v in pair.values()
                ],
            )
