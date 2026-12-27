"""Build two disconnected, unscored annotation pages from the original blank forms."""

import argparse
import csv
import hashlib
import json
import random
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
B = runpy.run_path(str(HERE / "blind.py"))
TEMPLATE = HERE / "review_page.html"
SLOT = "__BLANK_FORM_DATA__"


def render(path, items):
    if path.name not in {"rater1.csv", "rater2.csv"}:
        raise ValueError("unexpected form")
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, strict=True)
        if next(reader, None) != B["HEADER"]:
            raise ValueError("bad header")
        samples = {}
        for row in reader:
            if len(row) != 6 or any(row[3:]):
                raise ValueError("use only unscored templates")
            key, history, response = row[:3]
            if (
                key in samples
                or key not in items
                or (history, response) != items[key][:2]
            ):
                raise ValueError("duplicate or edited row")
            samples[key] = [history, response]
    if not items or samples.keys() != items.keys():
        raise ValueError("missing samples")
    # The order is part of each sealed blank, even if the labels are empty.
    order = sorted(items)
    random.Random({"rater1": 982, "rater2": 265}[path.stem]).shuffle(order)
    if list(samples) != order:
        raise ValueError("order does not match the original form")
    # Bind the checkpoint to the rater, order, header, labels, and exact content.
    payload = {
        "form": path.stem,
        "header": B["HEADER"],
        "choices": {key: sorted(options) for key, options in B["LABELS"].items()},
        "rows": [[key, *pair] for key, pair in samples.items()],
    }
    payload["version"] = hashlib.sha256(
        json.dumps(payload, separators=(",", ":")).encode()
    ).hexdigest()
    page = TEMPLATE.read_text(encoding="utf8")
    if page.count(SLOT) != 1:
        raise ValueError("ambiguous template")
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    return page.replace(
        SLOT,
        text.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026"),
    )


def build(directory, output, verify=False):
    items = B["examples"]()
    pages = {i: render(directory / f"rater{i}.csv", items) for i in (1, 2)}
    if not verify:
        output.mkdir(parents=True, exist_ok=False)
    for i, page in pages.items():
        path = output / f"rater{i}.html"
        if not verify:
            with path.open("x", encoding="utf8", newline="\n") as stream:
                stream.write(page)
        if path.read_text(encoding="utf8") != page:
            raise ValueError("review page drift")
    return len(items)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("directory", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--verify", action="store_true")
    args = cli.parse_args()
    print("Unscored items per form", build(args.directory, args.output, args.verify))
