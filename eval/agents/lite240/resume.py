"""Continue disjoint chunks after a validation stop. No extra sends on invalid output."""

import getpass
import json
import runpy
import sys
from pathlib import Path


def main():
    if not sys.stdin.isatty():
        raise SystemExit("Terminal required")
    root = Path(__file__).resolve().parent
    log = root / "calls.jsonl"
    key = getpass.getpass("Key (hidden): ")
    getpass.getpass = lambda _: key
    sys.argv = [str(root / "run.py"), "live"]
    for _ in range(50):
        size = len(log.read_text(encoding="utf8").splitlines()) if log.exists() else 0
        runpy.run_path(sys.argv[0], run_name="__main__")
        rows = [json.loads(line) for line in log.read_text(encoding="utf8").splitlines()]
        print("Recorded", len(rows), flush=True)
        if not rows[size:] or len({row["id"] for row in rows}) == 480:
            return
        if any(row["status"] not in ("OK", "INVALID") for row in rows[size:]):
            return


if __name__ == "__main__":
    main()
