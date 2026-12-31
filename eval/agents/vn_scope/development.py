"""Post-run regression only. Do not include in the blind comparison."""
import json
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
scope = runpy.run_path(str(HERE / "post_review.py"))["Revised"]
bench = runpy.run_path(str(HERE / "compare.py"))


def predict(rows):
    outputs = {}
    for row in rows:
        session = scope()
        outputs[row["id"]] = [session.step(t) for t in row["turns"]]
    return outputs


def rerun():
    rows = bench["load"](HERE / "input.json")
    outputs = predict(rows)
    groups = bench["check_dataset"](rows, bench["reviewed_labels"](bench["load"](HERE / "oracle.json")))
    counts, _, _ = bench["score"](groups, outputs)
    return {key: value for key, value in counts.items() if "/" not in key}


def previous():
    directory, runner = bench["H"], bench["runner"]
    runner["locked"]("corpus.lock.json", [directory / "input.json", directory / "oracle.json"])
    rows = runner["load"](directory / "input.json")
    outputs = predict(rows)
    counts, _, _ = runner["score"](rows, runner["load"](directory / "oracle.json"), outputs, bench["kb"])
    return {key: value for key, value in counts.items() if "/" not in key}


if __name__ == "__main__":
    print("Development only. These cases were used in revision.")
    print(json.dumps({"scope72": rerun(), "review240": previous()}, indent=2))
