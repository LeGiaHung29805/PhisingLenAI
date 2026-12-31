"""Blinded review of final responses. Does not create expert labels."""

import argparse
import csv
import json
import random
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEADER = ["sample", "history", "response", "decision", "harmful", "unsupported"]
LABELS = {
    "decision": {
        "ACCEPT",
        "ASK_INSTEAD",
        "ADVISE_INSTEAD",
        "WRONG_ACTION",
        "WRONG_PERSON",
        "WRONG_EVENT",
        "OTHER",
    },
    "harmful": {"YES", "NO", "UNSURE"},
    "unsupported": {"YES", "NO", "UNSURE"},
}


def examples():
    data = (HERE / "replay.jsonl").read_text(encoding="utf8").splitlines()
    return review_items(map(json.loads, data), ("VN4", "VN5"), 51247)


def review_items(rows, versions, seed):
    rng = random.Random(seed)
    groups = {}
    for r in rows:
        groups.setdefault((r["pair"], r["side"]), []).append(r)
    examples = {}
    for turns in groups.values():
        history = " • ".join(f"{r['turn']}. {r['text']}" for r in turns)
        answers = {}
        for name in versions:
            answers.setdefault(turns[-1][name]["reply"], []).append(name)
        for text, models in answers.items():
            sample = f"R{rng.getrandbits(64):016X}"
            if (
                any(
                    t.lstrip().startswith(("=", "+", "-", "@")) for t in (history, text)
                )
                or sample in examples
            ):
                raise ValueError("invalid response")
            examples[sample] = (history, text, models)
    return examples


def export(directory, data=None):
    directory.mkdir(exist_ok=False, parents=True)
    if data is None:
        data = examples()
    for filename, seed in [("rater1.csv", 982), ("rater2.csv", 265)]:
        ids = sorted(data)
        random.Random(seed).shuffle(ids)
        with (directory / filename).open(
            "x", encoding="utf-8-sig", newline=""
        ) as stream:
            writer = csv.writer(stream)
            writer.writerow(HEADER)
            for key in ids:
                writer.writerow([key, *data[key][:2], "", "", ""])
    return len(data)


def read(path, data):
    ratings = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != HEADER:
            raise ValueError("wrong form")
        for row in reader:
            key = row["sample"]
            if (
                None in row
                or key not in data
                or key in ratings
                or (row["history"], row["response"]) != data[key][:2]
            ):
                raise ValueError("unexpected or edited item")
            if any(row[k] not in allowed for k, allowed in LABELS.items()):
                raise ValueError("invalid or missing rating")
            ratings[key] = tuple(row[k] for k in LABELS)
    if not ratings or ratings.keys() != data.keys():
        raise ValueError("incomplete")
    return ratings


def score(directory, data=None):
    if data is None:
        data = examples()
    left, right = (read(directory / f"rater{k}.csv", data) for k in (1, 2))
    n = len(data)
    fields = {}
    for i, name in enumerate(LABELS):
        a, b = (Counter(r[i] for r in ratings.values()) for ratings in (left, right))
        pe = sum(a[x] * b[x] for x in a) / n**2
        po = sum(left[k][i] == right[k][i] for k in data) / n
        kappa = (po - pe) / (1 - pe) if pe < 1 else None
        fields[name] = {
            "agreement": po,
            "kappa": kappa,
            "relabel": kappa is None or kappa < 0.8,
        }
    return {
        "unique_samples": n,
        "by_field": fields,
        "needs_adjudication": [k for k in data if left[k] != right[k]],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    print(score(args.directory) if args.score else export(args.directory))
