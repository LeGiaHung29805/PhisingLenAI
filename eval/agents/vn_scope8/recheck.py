"""Recompute reports in a scratch directory. No API key or provider requests."""

import argparse
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from run import BASE, ROOT, check_lock, digest, read
from score import check
from score_timing import valid_prefix


def validate(ref, lite):
    check_lock()
    manifest = read("results.lock.json")
    for name, expected in manifest.items():
        actual = digest((ROOT / name).read_text(encoding="utf8"))
        check(actual == expected, "modified file " + name)
    for first in (-1, 0, 1, 2, False):
        for last in (-1, 0, 1, 2, True):
            for planned in (False, True):
                prefix = [{"calls": first}, {"calls": last}]
                legal = type(first) is int and type(last) is int and 0 <= first <= last == int(planned)
                check(valid_prefix(prefix, planned) == legal, "invalid budget acceptance")

    with TemporaryDirectory(prefix="vn8-recheck-") as scratch:
        root = Path(scratch)
        folder = root / BASE.relative_to(ROOT)
        expected_reports = ["metrics.json", "diagnostics.json", "pairs.json", "coverage.json"]
        jobs = ["score_timing.py", "verify.py", "coverage_review.py"]
        if lite:
            jobs.append("regress.py")
            expected_reports.extend(["regression.json", "review.md"])
        names = set(manifest) | set(read("freeze.json")) | set(read("data.lock.json"))
        for name in names:
            check(not Path(name).is_absolute() and ".." not in Path(name).parts, "unsafe path")
            source = ROOT / name
            if source.name in expected_reports:
                continue
            target = root / source.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes())
        # Resolve the project modules from the isolated copy, including on editable installs.
        for namespace in ("src/phisinglenai", "src/phisinglenai/agents"):
            (root / namespace / "__init__.py").touch()
        for script in jobs:
            args = [sys.executable, "-X", "utf8", str(folder / script), "--ref", str(ref.resolve())]
            if script == "regress.py":
                args.extend(["--lite", str(lite.resolve())])
            subprocess.run(args, cwd=root, check=True, stdout=subprocess.DEVNULL)
        for name in expected_reports:
            check(
                (folder / name).read_text(encoding="utf8") == (BASE / name).read_text(encoding="utf8"),
                "recomputed report changed " + name,
            )
        print("Verified both locks, budget controls and", len(expected_reports), "recomputed reports")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ref", type=Path, required=True)
    parser.add_argument("--lite", type=Path)
    args = parser.parse_args()
    validate(args.ref, args.lite)
