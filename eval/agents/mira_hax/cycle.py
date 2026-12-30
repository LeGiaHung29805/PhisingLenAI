"""Paired offline runs with a deterministic failure list for the next iteration."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from .loop import GATE_LANES, compare, read
from .probe import HERE, ROOT
from .state import require


def review(control, tested, previous):
    require(
        control["candidate"] == tested["candidate"]
        and control["policy"] == "first"
        and tested["policy"] == "kb",
        "Candidate changed between arms",
    )
    require(
        compare(control, tested) == tested["comparison"], "Paired results do not match"
    )
    require(
        previous["policy"] == "kb", "Use a kb baseline for comparison across revisions"
    )
    paired = compare(previous, tested)
    lanes = {}
    for lane in GATE_LANES:
        rows = {k: v for k, v in tested["records"].items() if v["lane"] == lane}
        lanes[lane] = {
            "previous": previous["metrics"][lane]["pass"],
            "now": tested["metrics"][lane]["pass"],
            "n": len(rows),
            "failures": sorted(k for k, r in rows.items() if not r["ok"]),
        }
    changes = tested["comparison"]
    return {
        "candidate": tested["candidate"],
        "benchmark": tested["benchmark"],
        "selector_comparison": {
            "fixed": changes["fixed"],
            "regressed": changes["regressed"],
        },
        "since_previous": paired,
        "metrics": lanes,
        "regression_free": not paired["new_failures"],
        "quality_pass": all(tested["gates"].values()) and not paired["new_failures"],
    }


def execute(root, policy, comparison=None):
    out = root / policy
    cmd = [
        sys.executable,
        "-X",
        "utf8",
        "-m",
        "eval.agents.mira_hax",
        "--selector",
        policy,
        "--out",
        str(out),
    ]
    if comparison:
        cmd.extend(["--compare", str(comparison)])
    subprocess.run(cmd, cwd=ROOT, check=True, timeout=150, stdout=subprocess.DEVNULL)
    return read(out / "result.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--previous", type=Path, default=HERE / "results/kb.json")
    parser.add_argument(
        "--gate",
        action="store_true",
        help="Require the entire offline exercise to pass.",
    )
    args = parser.parse_args()
    base = read(args.previous)
    out = args.out.resolve()
    if out.exists():
        parser.error("Use a new directory for each cycle")
    out.mkdir(parents=True, exist_ok=False)
    control = execute(out, "first")
    result = execute(out, "kb", out / "first/result.json")
    data = review(control, result, base)
    with (out / "cycle.json").open("x", encoding="utf8", newline="\n") as f:
        json.dump(data, f, sort_keys=True, indent=2, ensure_ascii=False)
        f.write("\n")
    for lane, r in data["metrics"].items():
        print(
            f"{lane:8} {r['previous']} -> {r['now']}/{r['n']}   {' '.join(r['failures'])}"
        )
    print("No new failed checks:", data["regression_free"])
    print("All offline gates passed:", data["quality_pass"])
    print("Review:", out / "kb/queue.csv")
    if not data["regression_free"]:
        return 3
    return 2 if args.gate and not data["quality_pass"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
