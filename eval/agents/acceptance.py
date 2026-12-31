"""Inventory and review gate for the runtime cases in specification 003.

Local experiments are kept outside this register. A complete register is only
ready for review. This program cannot authorize deployment, publishing or merging.
"""

import argparse
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

SPEC = (
    Path(__file__).resolve().parents[2]
    / "docs/specs/003-agent-orchestrator-monitoring/08-acceptance"
)
GROUPS = {
    "O-": 8,
    "Q-": 5,
    "R-": 5,
    "L-": 4,
    "I-": 1,
    "M-": 4,
    "A-": 4,
    "E-": 2,
    "CX": 12,
    "SV": 7,
    "RV": 10,
}
STAGES = {
    "state": ("O-", "Q-", "A-01"),
    "guidance": ("R-", "Q-", "I-", "M-01"),
    "explanation": ("L-", "I-", "E-"),
    "operations": ("M-", "A-", "E-"),
    "context": ("CX",),
    "site_vi": ("SV",),
    "review": ("RV",),
}
ROW = re.compile(
    r"^\| ([A-Z]-\d\d|CX\d\d|SV\d\d|RV\d\d) \| (.+?) \| (.+?) \|$", re.MULTILINE
)
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,95}")
STATES = ("NOT_RUN", "HOLD", "BLOCK", "PASS")
BIND = ("case_id", "input_ref", "expected")
RECEIPT = (
    "commit",
    "run_id",
    "version_set",
    "actual",
    "evidence_ref",
    "trace_ref",
    "audit_ref",
    "reviewer",
    "reviewed_at",
)


def template():
    registry = {}
    for source in ("spec.md", "review.md"):
        text = (SPEC / source).read_text(encoding="utf-8-sig")
        for key, fixture, expected in ROW.findall(text):
            if key in registry:
                raise ValueError("duplicate case")
            registry[key] = {
                "case_id": key,
                "input_ref": fixture,
                "expected": expected,
                "result": "NOT_RUN",
                **dict.fromkeys(RECEIPT),
            }
    ids = {f"{key}{idx:02}" for key, n in GROUPS.items() for idx in range(1, n + 1)}
    if set(registry) != ids:
        raise ValueError("runtime case inventory drift")
    return {"scope": "RUNTIME_003", "cases": list(registry.values())}


def validate_receipt(row):
    if row["result"] == "NOT_RUN":
        if any(row[k] is not None for k in RECEIPT):
            raise ValueError("unrun case has evidence")
        return
    if any(not isinstance(row[k], str) or not row[k] for k in RECEIPT):
        raise ValueError("missing runtime evidence")
    if not re.fullmatch(r"[0-9a-f]{40}", row["commit"]):
        raise ValueError("need a pinned commit")
    for key in RECEIPT:
        if key not in ("commit", "reviewed_at") and not IDENTIFIER.fullmatch(row[key]):
            raise ValueError("use redacted tokens, not raw evidence")
    if datetime.fromisoformat(row["reviewed_at"]).utcoffset() is None:
        raise ValueError("review time must have a timezone")


def gate(states):
    values = set(states)
    if not values or not values.issubset(STATES):
        raise ValueError("invalid stage")
    if "BLOCK" in values:
        return "BLOCK"
    if "HOLD" in values or "NOT_RUN" in values:
        return "HOLD"
    return "REVIEW_REQUIRED"


def review(report):
    if (
        not isinstance(report, dict)
        or set(report) != {"cases", "scope"}
        or report["scope"] != "RUNTIME_003"
    ):
        raise ValueError("runtime evidence only")
    prescribed = {x["case_id"]: x for x in template()["cases"]}
    rows = report["cases"]
    if not isinstance(rows, list) or len(rows) != len(prescribed):
        raise ValueError("missing cases")
    seen = {}
    runs = set()
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("case_id"), str):
            raise TypeError("invalid record")
        key = row["case_id"]
        expected = prescribed.get(key)
        if key in seen or not expected or set(row) != set(expected):
            raise ValueError("unexpected case")
        if any(row[k] != expected[k] for k in BIND) or row["result"] not in STATES:
            raise ValueError("wrong fixture or status")
        validate_receipt(row)
        if row["result"] != "NOT_RUN":
            runs.add((row["commit"], row["run_id"], row["version_set"]))
        seen[key] = row["result"]
    if len(runs) > 1:
        raise ValueError("do not combine unrelated runs")
    counts = Counter(seen.values())
    return {
        "decision": gate(seen.values()),
        "counts": {k: counts[k] for k in STATES},
        "stages": {
            name: gate(s for key, s in seen.items() if key.startswith(prefix))
            for name, prefix in STAGES.items()
        },
    }


def unique_fields(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate field in evidence")
    return obj


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    args = parser.add_mutually_exclusive_group()
    args.add_argument("--init", type=Path)
    args.add_argument("--review", type=Path)
    opt = parser.parse_args()
    report = template()
    if opt.init:
        with opt.init.open("x", encoding="utf8", newline="\n") as f:
            f.write(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    if opt.review:
        report = json.loads(
            opt.review.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_fields
        )
    print(json.dumps(review(report), indent=2))
