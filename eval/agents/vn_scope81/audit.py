"""Read-only, offline verification. No generation or model endpoint."""

import argparse
import json
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]


def verify(ref, lite):
    pinned = json.loads((BASE / "results.lock.json").read_text(encoding="utf8"))
    for filename, expected in pinned.items():
        path = (ROOT / filename).resolve()
        if (
            not path.is_relative_to(ROOT)
            or sha256(path.read_text(encoding="utf8").encode()).hexdigest() != expected
        ):
            raise ValueError("result changed " + filename)
    subprocess.run([sys.executable, "-X", "utf8", str(BASE / "check.py"), "--ref", str(ref)], check=True)
    from cases import new_cases, old_cases

    for filename, content in (("prior-cases", old_cases()), ("review", new_cases())):
        if (BASE / (filename + ".md")).read_text(encoding="utf8") != content:
            raise ValueError("case report changed")
    if lite:
        from diagnose import report
        from regression import regression

        for name, compute in (("development", regression), ("after_review", report)):
            if compute(ref, lite) != json.loads((BASE / (name + ".json")).read_text(encoding="utf8")):
                raise ValueError("changed replay " + name)
    print("Checked", len(pinned), "result hashes, both case reports and all requested replays")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--ref", required=True, type=Path)
    p.add_argument("--lite", type=Path)
    args = p.parse_args()
    verify(args.ref, args.lite)
