"""Causal decomposition for disposable replay workers only. No SQL text or IDs saved."""

import hashlib
import json
import os
from contextvars import ContextVar
from time import perf_counter_ns

from sqlalchemy import event

from phisinglenai.api.middleware import RequestBoundary
from phisinglenai.observability.service import RequestTrace

row = ContextVar("phase", default=None)


def mark(name):
    record = row.get()
    if record is not None:
        record[name] = perf_counter_ns()


class Timer:
    def __init__(self, sem, kind):
        self.sem, self.kind = sem, kind

    async def acquire(self):
        mark(self.kind + "_start")
        result = await self.sem.acquire()
        mark(self.kind + "_in")
        return result

    def release(self):
        mark(self.kind + "_end")
        self.sem.release()

    async def __aenter__(self):
        await self.acquire()

    async def __aexit__(self, *args):
        self.release()


def install(app, folder, arm=None):
    assert (
        os.environ.get("PLA_ACCOUNT_DIAG") == "1" and app.state.settings.env == "replay"
    )
    if arm is not None:
        compare_protocols(arm)
    if os.getenv("PLA_PIN_DETAILS") == "1":
        assert arm is None
        install_details(app.state.database.engine)
    boundary = app.middleware_stack
    while not isinstance(boundary, RequestBoundary):
        boundary = boundary.app
    boundary._receipts = Timer(boundary._receipts, "receipt")
    boundary._admission = Timer(boundary._admission, "handler")
    records = {}
    salt = os.environ["PLA_STUDY_SALT"]
    original, emit = RequestBoundary.__call__, RequestTrace._new_event

    async def measured(self, scope, receive, send):
        if scope["type"] != "http" or not scope["path"].endswith("/analyze"):
            return await original(self, scope, receive, send)
        record = {"start": perf_counter_ns()}
        token = row.set(record)
        try:
            return await original(self, scope, receive, send)
        finally:
            mark("sent")
            row.reset(token)
            key = salt + str(scope["state"]["trace_id"])
            records[hashlib.sha256(key.encode()).hexdigest()[:24]] = record

    def measured_event(self, stage, status, reason, *args, **kwargs):
        mark(reason if stage == "idempotency_checked" else stage)
        return emit(self, stage, status, reason, *args, **kwargs)

    RequestBoundary.__call__ = measured
    RequestTrace._new_event = measured_event

    @event.listens_for(app.state.database.engine, "before_cursor_execute")
    def begin(conn, cursor, sql, params, ctx, many):
        if row.get() is not None:
            ctx.job_metric = "quota" if "request_quota" in sql else "sql"
            if "UPDATE app.idempotency SET resource_id" in sql:
                mark("update_start")
                ctx.job_resource = True
            ctx.job_start = perf_counter_ns()

    @event.listens_for(app.state.database.engine, "after_cursor_execute")
    def end(conn, cursor, sql, params, ctx, many):
        item = row.get()
        if item is not None and hasattr(ctx, "job_start"):
            if getattr(ctx, "job_resource", False):
                mark("update_done")
            name = ctx.job_metric
            item[name] = item.get(name, 0) + perf_counter_ns() - ctx.job_start
            item["calls"] = item.get("calls", 0) + 1

    def save():
        (folder / "account.json").write_text(json.dumps(records), encoding="ascii")

    return save


def compare_protocols(arm):
    """For a disposable worker only. A shared integer is set between bursts.

    0 = separate timeout, immutable writes and pin checks, ordinary reads
    1 = group timeout, writes and checks, ordinary reads
    2 = also group BEGIN with each first read
    """
    from sqlalchemy import text

    from phisinglenai.assessment import service as assessment
    from phisinglenai.orchestrator import service as orchestrator
    from phisinglenai.persistence import wire

    assert os.environ["PLA_ACCOUNT_DIAG"] == os.environ["PLA_COMPARE_WIRE"] == "1"
    original = orchestrator.save_assessment
    grouped = assessment.assessment_writes
    read = assessment.first_read

    def save(conn, **kwargs):
        if arm.value == 0:
            ms = kwargs.pop("timeout_ms")
            assert ms and kwargs["deployment"].mode == "B1"
            conn.execute(
                text("SELECT set_config('statement_timeout', :limit, true)"),
                {"limit": f"{ms}ms"},
            )
        return original(conn, **kwargs)

    def writes(conn, enabled, checks):
        assert enabled and checks
        return grouped(conn, enabled, None if arm.value == 0 else checks)

    def first(*args, **kwargs):
        if arm.value != 2:
            kwargs["enabled"] = False
        return read(*args, **kwargs)

    orchestrator.save_assessment = save
    assessment.assessment_writes = writes
    # complete() imports the function locally from wire on each call.
    # The module-level binding in assessment is used for post-commit reads.
    assessment.first_read = wire.first_read = first


def install_details(engine):
    """Wall time, not a WAL meter. Restrict to the single immutable P1 transaction."""
    from contextlib import contextmanager

    from phisinglenai.assessment import service

    writes = service.assessment_writes
    commit = engine.dialect.do_commit

    @contextmanager
    def grouped(conn, enabled, checks):
        mark("batch_start")
        with writes(conn, enabled, checks) as queued:
            yield queued
            mark("before_sync")
        mark("after_sync")

    def timed_commit(dbapi_connection):
        item = row.get()
        if item is None or "after_sync" not in item or "COMPLETE" in item:
            return commit(dbapi_connection)
        mark("commit_start")
        result = commit(dbapi_connection)
        mark("commit_done")
        return result

    service.assessment_writes = grouped
    engine.dialect.do_commit = timed_commit
