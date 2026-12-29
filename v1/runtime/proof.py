"""Reduce the workstation runs to aggregate receipts. Never include individual session data."""

import argparse
import hashlib
import json
from pathlib import Path

import stack


def require(value):
    if not value:
        raise ValueError("Incomplete run")


def burst(path):
    require(json.loads((path / "suite.json").read_bytes()) == {"stage": "burst", "passed": True})
    rows = json.loads((path / "burst.json").read_bytes())
    require(len(rows) == 7)
    require(
        all(
            row["codes"] == {"200": row["n"]} and (row["mode"] == "SUPPORT" or row["parity"] == row["n"])
            for row in rows
        )
    )
    return rows


def main():
    parser = argparse.ArgumentParser()
    for arg in ["numpy18", "native18", "native16"]:
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    require(stack.status())
    probe = stack.read("probe.json")
    restore = stack.read("restore.json")
    maintenance = stack.read("work.json")
    check = stack.read("native.json")
    require(stack.native()["PLA_REPLAY_SHA256"] == check["module"])
    require(
        len(set(probe["accounts"])) == 7 and probe["networkLeaks"] == 0 and probe["unauthorized"] == 22
    )
    require(
        probe["local"]
        == [
            "PART_PAID",
            "UNPAID",
            "RETRACT",
            "DISPLAY",
            "CREDITED",
            "RETRACT",
            "ACCESS_DENIED",
            "ACCESS_GIVEN",
            "RETRACT",
        ]
        and probe["unknown"] == "GENERAL"
    )
    require(probe["workerFailure"] == "manual" and "incidents" in probe)
    require(len(probe["revisions"]) == 6 and sum(x["writes"] for x in probe["revisions"].values()) == 11)
    require(len(set(probe["guides"])) == 12 and probe["trace_audited"] and probe["revoked_ticket"])
    require(probe["dispatch_ledger"] == 0 and probe["marker_tables"] == 4)
    require(restore["result"] == "MATCH" and restore["drift"] == "BLOCKED" and restore["checks"] == 23)
    require(restore["isolated_alert"]["incidents"] == 1 and maintenance["ok"])
    capacity = []
    for n in (2, 4, 6):
        run = stack.read(f"capacity-{n}.json")
        require(run["workers"] == n and run["networkLeaks"] == 0)
        require(
            {(r["mode"], r["parallel"], r["n"]) for r in run["samples"]}
            == {(mode, k, 60) for mode in ["B1", "B3"] for k in (1, 10, 30)}
        )
        capacity.append(run)
    summary = {
        "scope": "workstation replay / synthetic",
        "app_manifest_sha256": hashlib.sha256((stack.APP / ".v1-files.json").read_bytes()).hexdigest(),
        "active_workers": len(stack.PUBLIC["ports"]),
        "profile": check,
        "https": probe,
        "restore": restore,
        "maintenance": {k: v for k, v in maintenance.items() if k != "at"},
        "capacity": capacity,
        "isolated_bursts": {k: burst(p) for k, p in vars(args).items()},
    }
    (stack.HERE.parent / "runtime-evidence.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf8", newline="\n"
    )


if __name__ == "__main__":
    main()
