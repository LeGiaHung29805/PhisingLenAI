"""Run the offline Mira regression loop from the repository root."""

import argparse
import json
import os
import sys
from pathlib import Path

from .loop import read, run

OWNERS = {
    "route": "frontend/src/services/mira.ts",
    "view": "frontend/src/features/assessment/AssessmentReport.tsx",
    "explain": "src/phisinglenai/agents/mira.py",
    "path": "eval/agents/mira_hax/selector.py",
    "guard": "eval/agents/mira_hax/selector.py",
}


def queue(data):
    rows = ["case,lane,reason,review_path"]
    for key, r in sorted(data["records"].items()):
        for flag in r["failed"]:
            rows.append(",".join((key, r["lane"], flag, OWNERS[r["lane"]])))
    return "\n".join(rows) + "\n"


def offline(event, args):
    if event in {"socket.connect", "socket.sendto", "socket.getaddrinfo", "os.system"}:
        raise RuntimeError("Offline tests only")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--selector", default="kb", choices=["first", "kb"])
    parser.add_argument("--compare", type=Path)
    parser.add_argument("--gate", action="store_true")
    args = parser.parse_args()
    if args.out.exists() and (not args.out.is_dir() or any(args.out.iterdir())):
        parser.error("Choose a new or empty output directory")
    for k in list(os.environ):
        if k.startswith(
            (
                "GEMINI",
                "GOOGLE_API",
                "OPENAI",
                "PLA_",
                "OIDC",
                "PG",
                "M12_",
                "DATABASE",
                "CONTEXT_TEST",
                "VITE_",
                "NODE_OPTIONS",
            )
        ):
            del os.environ[k]
    sys.addaudithook(offline)
    result = run(args.selector, read(args.compare) if args.compare else None)
    args.out.mkdir(parents=True, exist_ok=True)
    for name, body in (
        ("queue.csv", queue(result)),
        (
            "result.json",
            json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
        ),
    ):
        with (args.out / name).open("x", encoding="utf8", newline="\n") as f:
            f.write(body)
    print(
        json.dumps(
            {k: v for k, v in result.items() if k not in ("records", "guided_v1")}
        )
    )
    return 2 if args.gate and not all(result["gates"].values()) else 0


if __name__ == "__main__":
    raise SystemExit(main())
