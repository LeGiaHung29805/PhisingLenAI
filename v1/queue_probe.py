"""Optional timings for disposable replay workers. Never write a request identifier."""

import asyncio
import json
import os
from pathlib import Path
from time import perf_counter

from phisinglenai.api.middleware import RequestBoundary


class Meter:
    """Delegate to the actual semaphore, with one reading for each acquire."""

    def __init__(self, inner):
        self.inner = inner
        self.active = {}
        self.timings = []

    async def measure(self, phase):
        before = perf_counter()
        result = await self.inner.acquire()
        after = perf_counter()
        self.active[asyncio.current_task()] = (phase, after, (after - before) * 1000)
        return result

    async def __aenter__(self):
        await self.measure("receipt")

    async def __aexit__(self, *args):
        self.release()

    async def acquire(self):
        return await self.measure("handler")

    def release(self):
        phase, start, wait = self.active.pop(asyncio.current_task())
        self.timings.append((phase, start, wait, (perf_counter() - start) * 1000))
        self.inner.release()


def install(app):
    boundary = app.middleware_stack
    while boundary is not None and not isinstance(boundary, RequestBoundary):
        boundary = getattr(boundary, "app", None)
    assert boundary is not None and boundary._admission is not None
    gate = Meter(boundary._admission)
    boundary._admission = gate
    other = Meter(boundary._receipts)
    boundary._receipts = other

    from phisinglenai.api import middleware

    original = middleware.run_in_threadpool
    spans = []

    async def timed(function, *args, **kw):
        name = getattr(function, "__name__", "")
        if name not in ("persist_receipt", "finish"):
            return await original(function, *args, **kw)
        at = perf_counter()
        try:
            return await original(function, *args, **kw)
        finally:
            spans.append((name, at, (perf_counter() - at) * 1000))

    middleware.run_in_threadpool = timed

    def save():
        output = Path(os.environ["M12_EVIDENCE_DIR"]) / f"wait-{os.getpid()}.json"
        output.write_text(
            json.dumps([gate.timings + other.timings, spans]), encoding="ascii"
        )

    return save


def summarize(folder, windows, report):
    """Windows perf_counter is common to all processes. Exclude the 12 references."""
    samples, spans = [], []
    files = list(folder.glob("wait-*.json"))
    assert len(files) == report[0]["workers"]
    for file in files:
        holds, calls = json.loads(file.read_bytes())
        samples.extend(holds)
        spans.extend(calls)
    total = sum(r["n"] for r in report)
    assert len(samples) == 2 * (total + 12)
    summary = []
    for (start, end), row in zip(windows, report, strict=True):
        means, durations = {}, {}
        for phase in ("receipt", "handler"):
            times = [
                dt
                for label, at, dt, _ in samples
                if label == phase and start <= at <= end
            ]
            held = [
                dt
                for label, at, _, dt in samples
                if label == phase and start <= at <= end
            ]
            durations[phase] = round(sum(held) / len(held), 3)
            assert len(times) == row["n"]
            means[phase] = round(sum(times) / len(times), 3)
        for phase in ("persist_receipt", "finish"):
            calls = [
                dt
                for label, at, dt in spans
                if label == phase and start <= at <= end + 0.4
            ]
            assert len(calls) == row["n"], (phase, len(calls))
            durations[phase] = round(sum(calls) / len(calls), 3)
        access = row["trace"]["mean_ms"]["access"]
        queue = sum(means.values())
        summary.append(
            {
                "users": row["users"],
                "n": row["n"],
                "holding_ms": durations,
                "mean_wait_ms": means,
                "mean_both_ms": round(queue, 3),
                "mean_until_access_ms": access,
                "wait_fraction_pct": round(100 * queue / access, 2),
                "mean_other_until_access_ms": round(access - queue, 3),
            }
        )
    (folder / "admission.json").write_text(
        json.dumps(summary, indent=2), encoding="ascii"
    )


def cost_probe():
    """Timing only. Never store arguments, SQL, connection details or identifiers."""
    from functools import wraps
    from time import process_time_ns, thread_time_ns

    from phisinglenai.observability.service import RequestTrace, Telemetry
    from phisinglenai.orchestrator import service

    rows = []

    def attach(target, attr):
        original = getattr(target, attr)

        @wraps(original)
        def timed(*args, **kwargs):
            t0, before = perf_counter(), thread_time_ns()
            start = process_time_ns()
            try:
                return original(*args, **kwargs)
            finally:
                rows.append(
                    (
                        attr,
                        t0,
                        start,
                        process_time_ns(),
                        thread_time_ns() - before,
                        (perf_counter() - t0) * 1000,
                    )
                )

        setattr(target, attr, timed)

    for method in ("persist_receipt", "finish"):
        attach(RequestTrace, method)
    for method in (
        "claim",
        "select_deployment",
        "infer",
        "verify",
        "complete",
        "read_assessment",
    ):
        attach(service, method)
    from phisinglenai.assessment import service as assessment
    from phisinglenai.evidence import service as evidence
    from phisinglenai.inference.registry import Registry

    attach(assessment, "_confirm_pinned")
    attach(Registry, "predict")
    attach(evidence, "_explain")
    attach(service.AssessmentService, "analyze")
    attach(Telemetry, "_log")

    def save():
        output = Path(os.environ["M12_EVIDENCE_DIR"]) / f"cpu-{os.getpid()}.json"
        output.write_text(json.dumps(rows), encoding="ascii")

    return save


def db_probe(owner):
    """Observe waits on the disposable database, only with PLA_DIAG_QUEUE."""
    from collections import Counter
    from threading import Event, Thread

    stop, ready = Event(), Event()
    counts = Counter()
    samples = []

    def watch():
        with owner.connect() as db:
            db.execute("SET LOCAL stats_fetch_consistency=none")
            while not stop.is_set():
                db.execute("SELECT pg_stat_clear_snapshot()")
                rows = db.execute("""
                    SELECT state,wait_event_type,wait_event,count(*)
                      FROM pg_stat_activity
                     WHERE datname=current_database() AND pid<>pg_backend_pid()
                       AND backend_type='client backend' AND state<>'idle'
                     GROUP BY 1,2,3
                """).fetchall()
                if ready.is_set():
                    samples.append(perf_counter())
                    for state, kind, event, count in rows:
                        counts[" / ".join((state, kind or "-", event or "-"))] += count
                ready.set()
                stop.wait(0.005)

    thread = Thread(target=watch, daemon=True)
    thread.start()
    assert ready.wait(3)

    def finish():
        stop.set()
        thread.join(5)
        assert not thread.is_alive() and len(samples) > 1
        return {"polls": len(samples), "observations": dict(counts)}

    return finish


def resources(folder, windows, report, db_samples):
    from collections import Counter

    sets = [json.loads(p.read_bytes()) for p in folder.glob("cpu-*.json")]
    assert len(sets) == report[0]["workers"]
    results = []
    for (start, end), row, db in zip(windows, report, db_samples, strict=True):
        totals, counts, process = Counter(), Counter(), []
        times = Counter()
        for rows in sets:
            group = [r for r in rows if start <= r[1] <= end]
            process.append(max(r[3] for r in group) - min(r[2] for r in group))
            for name, _, _, _, elapsed, wall in group:
                times[name] += wall
                totals[name] += elapsed
                counts[name] += 1
        n = row["n"]
        assert all(
            counts[k] == n for k in ("analyze", "persist_receipt", "finish", "complete")
        )
        results.append(
            {
                "users": row["users"],
                "n": n,
                "database": db,
                "approx_api_cpu_ms_per_post": round(sum(process) / (1e6 * n), 3),
                "approx_api_cores": round(sum(process) / (1e9 * (end - start)), 2),
                "thread_cpu_ms_per_post_inclusive": {
                    name: round(totals[name] / (1e6 * n), 3) for name in sorted(totals)
                },
                "wall_ms_per_post_inclusive": {
                    name: round(times[name] / n, 3) for name in sorted(times)
                },
                "observed_calls": dict(sorted(counts.items())),
            }
        )
    (folder / "resources.json").write_text(
        json.dumps(results, indent=2), encoding="ascii"
    )
