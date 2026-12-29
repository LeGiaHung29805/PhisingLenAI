"""Paired local timing. Use only the trusted M12 checkout and the 12-row research replay."""

import importlib.util
import json
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from phisinglenai.evidence import explain
from phisinglenai.inference.b1 import counts
from phisinglenai.inference.bundle import Manifest, digest, load

BASELINE = "797630a4b0965fd0ed53d274eb626bab3f250c8b"


def module(baseline, name):
    p = baseline / "src/phisinglenai" / name
    modspec = importlib.util.spec_from_file_location("old" + p.stem, p)
    m = importlib.util.module_from_spec(modspec)
    sys.modules[modspec.name] = m
    modspec.loader.exec_module(m)
    return m


def main():
    baseline = Path(sys.argv[1]).resolve()
    root = Path(os.environ["M5_REPLAY_ROOT"])

    def git(*args):
        return subprocess.check_output(["git", "-C", baseline, *args], text=True).strip()

    if git("rev-parse", "HEAD") != BASELINE or git("status", "--porcelain", "--untracked-files=no"):
        raise ValueError("Expected a clean trusted M12 checkout")
    blob = (root / "run016-B1/manifest.json").read_bytes()
    man = Manifest.model_validate_json(blob)
    if man.status != "RESEARCH_ONLY":
        raise ValueError("Expected research replay")
    model = load(root, man.identity(digest(blob)), "replay").model
    ref = module(baseline, "evidence/explain.py")
    old = module(baseline, "inference/b1.py").B1(
        **{k: v for k, v in vars(model).items() if k != "reference"}
    )
    rows = json.loads((root / "reference.json").read_bytes())
    if len(rows) != 12:
        raise ValueError("Expected the 12 synthetic replay rows")
    inp = [(counts(r["url"]), np.array(r["features"][: len(explain.A)], dtype=np.float32)) for r in rows]
    results = [[], []]
    for n in range(21):
        for row, x in inp:
            both = []
            for idx in (n % 2, 1 - n % 2):
                now = time.perf_counter()
                m = (old, model)[idx]
                margins = m.margins(row, x)
                v = (ref, explain)[idx].explain_b1(m, man.calibration, x, row, now + 2)
                if n:
                    results[idx].append((time.perf_counter() - now) * 1000)
                both.append((margins, v.terms, v.base, v.raw, v.score))
            for a, b in zip(*both):
                np.testing.assert_array_equal(a, b)
    print(
        "identical",
        len(results[0]),
        "p50,p95,mean B1 compute+XAI",
        [
            (
                round(statistics.median(samples), 3),
                round(np.percentile(samples, 95), 3),
                round(statistics.mean(samples), 3),
            )
            for samples in results
        ],
    )


if __name__ == "__main__":
    main()
