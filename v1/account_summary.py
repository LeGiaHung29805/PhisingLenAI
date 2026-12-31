"""Publish aggregate principal controls only. No identifiers or raw messages."""

import argparse
import json
from pathlib import Path
from statistics import median

ORDER = [1, 30, 30, 1, 1, 30]
FIELDS = (
    "admission_wait",
    "receipt_wait",
    "receipt",
    "authorization",
    "quota_sql",
    "claim",
    "deployment",
    "inference",
    "evidence",
    "save_p1",
    "readback_response",
    "handler",
    "finish",
    "outside_api",
    "proxy",
    "client_network",
)


def check(valid):
    if not valid:
        raise ValueError("Invalid or incomplete diagnostic sample")


def summarize(path, *, details=False):
    meta = json.loads((path / "build.json").read_bytes())
    check(
        json.loads((path / "suite.json").read_bytes())
        == {"stage": "account", "passed": True}
    )
    check(meta["db"] == "pg15")
    name = "detail.json" if details else "account.json"
    data = json.loads((path / name).read_bytes())
    fields = FIELDS
    if details:
        phases = (
            "before_batch",
            "enqueue",
            "checks_and_sync",
            "final_update",
            "driver_commit",
            "other_in_save",
        )
        fields += phases
        for run in data:
            for group in ("means", "slowest_six", "fresh_means", "reused_means"):
                stats = run[group]
                check(all(stats[k] >= 0 for k in phases))
                check(abs(sum(stats[k] for k in phases) - stats["save_p1"]) < 0.005)
    check([r["accounts"] for r in data] == ORDER)
    check(
        all(
            r["n"] == 60
            and r["fresh"] == 20
            and 0 < r["p50_ms"] <= r["p95_ms"] <= r["p99_ms"]
            and 0 <= r["before_cpu_pct"] <= 100
            and 0 <= r["during_cpu_pct"] <= 100
            for r in data
        )
    )
    check(not list(path.glob("db-errors-*.jsonl")))
    result = {}
    for size in (1, 30):
        group = [r for r in data if r["accounts"] == size]
        result[str(size)] = {
            "p95_ms": median(r["p95_ms"] for r in group),
            "cpu_before_pct": median(r["before_cpu_pct"] for r in group),
            "cpu_during_pct": median(r["during_cpu_pct"] for r in group),
            "median_of_means_ms": {
                field: median(r["means"][field] for r in group) for field in fields
            },
        }
    return {
        "build": meta["build"],
        "edge": meta["edge"],
        "medians": result,
        "runs": data,
    }


def protocol_controls(path, after):
    meta = json.loads((path / "build.json").read_bytes())
    check(meta == {"db": "pg15", "build": after["build"], "edge": after["edge"]})
    check(
        json.loads((path / "suite.json").read_bytes())
        == {"stage": "account", "passed": True}
    )
    check(not list(path.glob("db-errors-*.jsonl")))
    runs = json.loads((path / "protocol.json").read_bytes())
    names = ("separate", "writes", "combined")
    order = (0, 1, 2, 2, 1, 0, 1, 2, 0, 0, 2, 1)
    check([r["protocol"] for r in runs] == [names[i] for i in order])
    result = {}
    for name in names:
        group = [r for r in runs if r["protocol"] == name]
        check(
            all(
                r["n"] == 60
                and r["accounts"] == 1
                and r["means"]["statements"] == (8 if name == "combined" else 10)
                for r in group
            )
        )
        result[name] = {
            "fresh": [r["fresh"] for r in group],
            "p95_ms": median(r["p95_ms"] for r in group),
            "cpu_before_pct": median(r["before_cpu_pct"] for r in group),
            "cpu_during_pct": median(r["during_cpu_pct"] for r in group),
            "median_of_means_ms": {
                field: median(r["means"][field] for r in group) for field in FIELDS
            },
        }
    return {"medians": result, "runs": runs}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--baseline", type=Path, nargs="+", required=True)
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--detail", type=Path, required=True)
    args = parser.parse_args()
    before, after = summarize(args.before), summarize(args.after)
    check(before["edge"] == after["edge"] and before["build"] != after["build"])
    detail = summarize(args.detail, details=True)
    check(detail["build"] == after["build"] and detail["edge"] == after["edge"])
    builds = set()
    baseline = []
    for path in args.baseline:
        run = json.loads(path.read_bytes())
        check(run["accounts"] == ["member"] and run["warmSockets"] is False)
        check(run["workers"] == 6 and run["b1_stages"]["request_finished"]["n"] == 192)
        check(run["networkLeaks"] == run["extra_sends"] == run["unauthorized"] == 0)
        sample = run["samples"][2]
        check(
            (sample["mode"], sample["parallel"], sample["n"], sample["fresh"]["n"])
            == ("B1", 30, 60, 20)
        )
        builds.add(run["build"])
        baseline.append(sample)
    check(len(builds) == 1)
    check(len({p.read_bytes() for p in args.baseline}) == len(baseline) >= 2)
    summary = {
        "diagnostic_only": True,
        "before": before,
        "after": after,
        "transaction_detail": detail,
        "protocol_controls": protocol_controls(args.protocol, after),
        "baseline_ui_sha256": builds.pop(),
        "baseline_capacity_30": baseline,
    }
    Path(__file__).with_name("p0-shared-study.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf8",
        newline="\n",
    )
    for group in (before, after):
        print(group["build"][:12], group["medians"])


if __name__ == "__main__":
    main()
