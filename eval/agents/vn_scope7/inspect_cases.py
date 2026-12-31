"""Render a local synthetic replay against VN5.1 or VN6.1 using the same UI."""

import argparse
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
m = runpy.run_path(str(HERE / "compare.py"))
tools = runpy.run_path(str(m["V5"] / "inspect_cases.py"))
BASELINES = ("VN51", "VN61")


def render(baseline="VN51"):
    if baseline not in BASELINES:
        raise ValueError("unknown baseline")
    result = m["load"](HERE / "results.json")
    return (
        tools["render_report"](
            result, result["paired"][baseline], m["replay"](), baseline, "VN7", "VN7"
        )
        .replace("VN-SCOPE-51", "VN-SCOPE-5.1")
        .replace("<label>VN51 ·", "<label>VN5.1 ·")
        .replace("VN-SCOPE-61", "VN-SCOPE-6.1")
        .replace("<label>VN61 ·", "<label>VN6.1 ·")
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--baseline", choices=BASELINES, default="VN51")
    args = parser.parse_args()
    args.path.parent.mkdir(exist_ok=True, parents=True)
    args.path.write_text(render(args.baseline), encoding="utf8", newline="\n")
