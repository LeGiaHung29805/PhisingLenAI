"""Reduce local test evidence to metrics and content digests, never raw sessions."""

import argparse
import hashlib
import json
import re
from pathlib import Path

from assemble import DEST


def read(folder, name):
    return json.loads((folder / name).read_bytes())


def verify(condition):
    if not condition:
        raise ValueError("incomplete V1 evidence")


def test_log(folder):
    current = folder / "test.log"
    return current if current.is_file() else folder.with_suffix(".log")


def evidence(folder, log):
    counts = re.findall(r"(\d+) passed,", log.read_text(encoding="utf8"))
    verify(len(counts) == 1 and "FAILED " not in log.read_text(encoding="utf8"))
    matrix = read(folder, "http-matrix.json")
    verify(
        len(matrix) == 60
        and all(any(200 <= int(s) < 300 and n for s, n in row.items()) for row in matrix.values())
    )
    cases = sorted(p.stem for p in (folder / "scenarios").glob("*.json"))
    verify(len(cases) == 26)
    data = {
        name: read(folder, name + ".json")
        for name in ("burst", "replay-016", "trace-window", "triage", "revocation")
    }
    verify(len(data["burst"]) == 7 and all(row["codes"] == {"200": row["n"]} for row in data["burst"]))
    verify(data["revocation"]["first_read_blocked"] == data["revocation"]["n"] == 20)
    return {
        "pytest": int(counts[0]),
        "operations": len(matrix),
        "http": matrix,
        "scenarios": cases,
        **(
            {
                "trace_faults": {
                    p.stem.removeprefix("trace-fault-"): json.loads(p.read_bytes())
                    for p in sorted(folder.glob("trace-fault-*.json"))
                }
            }
            if (folder / "trace-fault-lock.json").exists()
            else {}
        ),
        **data,
    }


def browser(folder):
    items = read(folder, "browser.json")["screens"]
    verify(all(item["axe"] for item in items))
    return {
        "axe": len(items),
        "widths": sorted({s["width"] for s in items}),
        "views": [s["name"] for s in items],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("pg16", type=Path)
    parser.add_argument("pg18", type=Path)
    parser.add_argument("browser", type=Path)
    parser.add_argument("xai", type=Path)
    parser.add_argument("--out", type=Path, default=Path(__file__).with_name("evidence.json"))
    args = parser.parse_args()
    verify(read(args.pg16, "suite.json") == {"stage": "api", "passed": True})
    verify(read(args.pg18, "suite.json") == {"stage": "api", "passed": True})
    verify(read(args.xai, "suite.json") == {"stage": "xai", "passed": True})
    verify("2 passed," in test_log(args.browser).read_text(encoding="utf8"))
    manifest = DEST / ".v1-files.json"
    for name, digest in json.loads(manifest.read_bytes()).items():
        verify(hashlib.sha256((DEST / name).read_bytes()).hexdigest() == digest)
    fingerprint = hashlib.sha256(manifest.read_bytes()).hexdigest()
    for folder, expected in (
        (args.pg16, "pg16"), (args.pg18, "pg18"), (args.browser, None), (args.xai, None)
    ):
        data = read(folder, "build.json")
        verify(data["build"] == fingerprint)
        if expected:
            verify(data["db"] == expected)
    verify(read(args.browser, "suite.json") == {"stage": "browser", "passed": True})
    result = {
        "build_sha256": fingerprint,
        "browser_db": read(args.browser, "build.json")["db"],
        "xai_db": read(args.xai, "build.json")["db"],
        "pg16": evidence(args.pg16, test_log(args.pg16)),
        "pg18": evidence(args.pg18, args.pg18 / "test.log"),
        "user": browser(args.browser),
        "admin": browser(args.browser / "admin"),
        "xai": browser(args.xai),
    }
    args.out.write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf8", newline="\n"
    )
