"""Paired read-only timing of the three B1 deployment checks on one live connection."""

import hashlib
import importlib.util
import subprocess
from dataclasses import astuple
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns

import stack

from phisinglenai.assessment.service import select_deployment
from phisinglenai.persistence import Database

# Original LATENCY input used by feature/integration-v1 at 452130d9c63e.
SOURCE = "28f5741d9663e7f6c10048e48162d6b86d9b6ba1:src/phisinglenai/assessment/service.py"
SHA = "34f873203a539f0bb46c7fb76b1ad01f42ffb0b7210e4c6418caa79ad7851804"


def baseline():
    body = subprocess.check_output(["git", "show", SOURCE], cwd=stack.ROOT)
    if hashlib.sha256(body).hexdigest() != SHA:
        raise ValueError("Unexpected reference")
    with TemporaryDirectory(dir=stack.HOME) as folder:
        file = Path(folder) / "baseline.py"
        file.write_bytes(body)
        spec = importlib.util.spec_from_file_location("baseline", file)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return module.select_deployment


def measure(db):
    variants = {"before": baseline(), "after": select_deployment}
    samples = {name: [] for name in variants}
    with db.engine.connect() as conn:
        for index in range(112):
            values = []
            # Alternate order, warm both plans before sampling. No input,
            # identity, prediction or user session is reused here.
            for name in reversed(variants) if index % 2 else variants:
                with conn.begin():
                    start = perf_counter_ns()
                    for lock in [False, True, False]:
                        row = variants[name](conn, "B1", lock=lock)
                        values.append(astuple(row))
                    elapsed = perf_counter_ns() - start
                    if index >= 12:
                        samples[name].append(elapsed / 1e6)
            if any(v != values[0] for v in values):
                raise ValueError("Different deployment result")
    return {
        name: {
            "n": len(series),
            "p50_ms": round(sorted(series)[49], 3),
            "p95_ms": round(sorted(series)[94], 3),
        }
        for name, series in samples.items()
    }


if __name__ == "__main__":
    db = Database(stack.dsn("webapp"), pool_size=1)
    try:
        results = measure(db)
        stack.write("deployment-timing.json", results)
        print(results)
    finally:
        db.close()
