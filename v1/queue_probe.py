"""Optional timings for disposable replay workers. Never write a request identifier."""

import json
import os
from pathlib import Path
from time import perf_counter

from phisinglenai.api.middleware import RequestBoundary


class Meter:
    """Delegate to the actual semaphore, with one reading for each acquire."""

    def __init__(self, inner):
        self.inner = inner
        self.timings = []

    async def measure(self, phase):
        before = perf_counter()
        result = await self.inner.acquire()
        after = perf_counter()
        self.timings.append((phase, after, (after - before) * 1000))
        return result

    async def __aenter__(self):
        await self.measure("receipt")

    async def __aexit__(self, *args):
        self.release()

    async def acquire(self):
        return await self.measure("handler")

    def release(self):
        self.inner.release()


def install(app):
    boundary = app.middleware_stack
    while boundary is not None and not isinstance(boundary, RequestBoundary):
        boundary = getattr(boundary, "app", None)
    assert boundary is not None and boundary._admission is not None
    gate = Meter(boundary._admission)
    boundary._admission = gate

    def save():
        output = Path(os.environ["M12_EVIDENCE_DIR"]) / f"wait-{os.getpid()}.json"
        output.write_text(json.dumps(gate.timings), encoding="ascii")

    return save


def summarize(folder, windows, report):
    """Windows perf_counter is common to all processes. Exclude the 12 references."""
    samples = []
    files = list(folder.glob("wait-*.json"))
    assert len(files) == report[0]["workers"]
    for file in files:
        samples.extend(json.loads(file.read_bytes()))
    total = sum(r["n"] for r in report)
    assert len(samples) == 2 * (total + 12)
    summary = []
    for (start, end), row in zip(windows, report, strict=True):
        means = {}
        for phase in ("receipt", "handler"):
            times = [dt for label, at, dt in samples if label == phase and start <= at <= end]
            assert len(times) == row["n"]
            means[phase] = round(sum(times) / len(times), 3)
        access = row["trace"]["mean_ms"]["access"]
        queue = sum(means.values())
        summary.append(
            {
                "users": row["users"],
                "n": row["n"],
                "mean_wait_ms": means,
                "mean_both_ms": round(queue, 3),
                "mean_until_access_ms": access,
                "wait_fraction_pct": round(100 * queue / access, 2),
                "mean_other_until_access_ms": round(access - queue, 3),
            }
        )
    (folder / "admission.json").write_text(json.dumps(summary, indent=2), encoding="ascii")
