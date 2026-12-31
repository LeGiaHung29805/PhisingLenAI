"""Reconstruct the three-version trace and run the shared post-hoc diagnostics."""

import json
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
m = runpy.run_path(str(HERE / "compare.py"))
tools = runpy.run_path(str(m["V5"] / "diagnose.py"))


def audit():
    return tools["audit"](m["replay"](), m["MODELS"], HERE)


if __name__ == "__main__":
    out = audit()
    target = HERE / "breakdown.json"
    if sys.argv[1:] == ["--write"]:
        with target.open("x", encoding="utf8", newline="\n") as dest:
            dest.write(json.dumps(out, indent=2) + "\n")
    m["check"](out == m["load"](target), "breakdown drift")
    print("Three versions audited.")
