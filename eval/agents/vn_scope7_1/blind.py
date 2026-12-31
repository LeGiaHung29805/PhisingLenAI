"""Export two empty forms, one entry per distinct edit response and final answer in each dialogue."""

import argparse
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
m = runpy.run_path(str(HERE / "compare.py"))
forms = runpy.run_path(str(m["V5"] / "blind.py"))
LABELS, HEADER = forms["LABELS"], forms["HEADER"]


def examples():
    rows = list(m["replay"]())
    latest = {(r["pair"], r["side"]): r["turn"] for r in rows}
    steps = [r for r in rows if r["turn"] < latest[r["pair"], r["side"]]]
    now = forms["review_items"](steps, m["MODELS"], 711983)
    recap = forms["review_items"](rows, m["MODELS"], 711984)
    if now.keys() & recap.keys():
        raise ValueError("conflicting sample keys")
    return now | recap


def export(directory):
    return forms["export"](directory, examples())


def score(directory):
    return forms["score"](directory, examples())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    print(score(args.directory) if args.score else export(args.directory))
