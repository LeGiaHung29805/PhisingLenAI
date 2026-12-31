"""Opt-in timing in the two isolated replay workers. Never store SQL or parameter values."""

import json
import os
from collections import Counter
from contextvars import ContextVar
from functools import wraps
from pathlib import Path
from time import perf_counter_ns, process_time_ns, thread_time_ns

from sqlalchemy import event

current = ContextVar("timing", default=None)


def wrap(target, method, name):
    original = getattr(target, method)

    @wraps(original)
    def timed(*args, **kwargs):
        row = current.get()
        if row is None:
            return original(*args, **kwargs)
        cpu = thread_time_ns()
        t = perf_counter_ns()
        try:
            return original(*args, **kwargs)
        finally:
            row[name] += perf_counter_ns() - t
            row[name + "_cpu"] += thread_time_ns() - cpu
            row[name + "_n"] += 1_000_000

    setattr(target, method, timed)


def install(app, pool):
    from phisinglenai.observability.service import RequestTrace
    from phisinglenai.orchestrator.service import AssessmentService

    engine = pool.engine
    wrap(engine.pool, "connect", "checkout")
    wrap(engine.pool, "_do_get", "pool")
    wrap(engine.dialect, "do_commit", "commit")
    wrap(engine.dialect, "do_rollback", "rollback")
    wrap(engine.dialect, "do_ping", "ping")
    wrap(RequestTrace, "persist_receipt", "ingress")
    wrap(RequestTrace, "finish", "terminal")
    wrap(AssessmentService, "analyze", "business")
    wrap(AssessmentService, "get", "readback")
    wrap(AssessmentService, "_score", "score")

    @event.listens_for(engine, "before_cursor_execute")
    def before(conn, cur, sql, params, ctx, many):
        if current.get() is not None:
            ctx.started_at = perf_counter_ns()

    @event.listens_for(engine, "after_cursor_execute")
    def after(conn, cur, sql, params, ctx, many):
        row = current.get()
        if row is not None:
            ns = perf_counter_ns() - ctx.started_at
            row["statements"] += ns
            row["statements_n"] += 1_000_000
            for token in (
                "request_quota",
                "principal",
                "deployment",
                "trace_event",
                "ops_ingress",
                "snapshot_row",
                "idempotency",
                "assessment_manifest",
            ):
                if token in sql:
                    row["sql_" + token] += ns
                    break

    path = Path(os.environ["M12_EVIDENCE_DIR"]) / f"worker-{os.getpid()}.jsonl"

    class Timing:
        def __init__(self, app):
            self.app = app

        async def __call__(self, scope, receive, send):
            if scope["type"] != "http" or not scope["path"].endswith("/analyze"):
                return await self.app(scope, receive, send)
            row = Counter()
            token = current.set(row)
            started = perf_counter_ns()
            row["start"] = started
            row["cpu_start"] = process_time_ns()

            async def emit(message):
                if message["type"] == "http.response.start":
                    row["respond"] = perf_counter_ns() - started
                await send(message)

            try:
                return await self.app(scope, receive, emit)
            finally:
                row["cpu_end"] = process_time_ns()
                current.reset(token)
                row["total"] = perf_counter_ns() - started
                with path.open("a", encoding="ascii") as out:
                    out.write(json.dumps({k: round(v / 1e6, 4) for k, v in row.items()}) + "\n")

    app.add_middleware(Timing)


def sample_database(owner, operation, concurrency, count, mode):
    """Snapshot the disposable cluster during the same incoming burst. No SQL text."""
    from threading import Event, Thread

    from tests.integration.test_replay_burst import measure

    if os.getenv("PLA_PROFILE_B1") != "1" or mode != "B1" or concurrency == 1:
        return measure(operation, concurrency, count)
    stop, ready = Event(), Event()
    samples = []

    def poll():
        with owner.connect() as db:
            db.execute("SET LOCAL stats_fetch_consistency=none")
            while not stop.is_set():
                db.execute("SELECT pg_stat_clear_snapshot()")
                rows = db.execute("""
                    SELECT state, wait_event_type, wait_event,
                        count(*), round(max(extract(epoch from clock_timestamp()-query_start))*1000,2)
                      FROM pg_stat_activity
                     WHERE datname=current_database() AND pid<>pg_backend_pid()
                       AND backend_type='client backend' AND state<>'idle'
                     GROUP BY 1,2,3
                """).fetchall()
                samples.append(
                    [(state, typ, event, n, float(ms or 0)) for state, typ, event, n, ms in rows]
                )
                ready.set()
                stop.wait(0.002)

    worker = Thread(target=poll, daemon=True)
    worker.start()
    try:
        assert ready.wait(3)
        return measure(operation, concurrency, count)
    finally:
        stop.set()
        worker.join(timeout=3)
        assert not worker.is_alive() and len(samples) > 1
        out = Path(os.environ["M12_EVIDENCE_DIR"]) / f"pg-{concurrency}.json"
        out.write_text(json.dumps(samples), encoding="ascii")
