"""D1–D7. A stale collector is a measurement state, never an API success proxy."""

import re
from datetime import UTC, datetime, timedelta
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request

from phisinglenai.observability.audit import record
from phisinglenai.observability.projection import safe_version
from phisinglenai.observability.queries import agentops, health, traces

from ..dependencies import Principal, require_role
from ..errors import Failure
from ..middleware import TRACE_BASE
from ..permissions import authorize_ticket, clock, finish_access, paginate
from .accounts import Limit

router = APIRouter()
Monitor = Annotated[Principal, Depends(require_role("SUPPORT", "AUDITOR"))]
Mode = Literal["B1", "B3", "B4"]
Status = Literal["OK", "DEGRADED", "ERROR", "DENIED", "PARTIAL"]


def window(
    request: Request,
    start: Annotated[datetime, Query(alias="from")],
    end: Annotated[datetime, Query(alias="to")],
    env: str | None = None,
    mode: Mode | None = None,
    version: str | None = None,
    status: Status | None = None,
):
    active = request.app.state.settings.env
    if env is not None and env != active:
        raise Failure(403)
    if start.tzinfo is None or end.tzinfo is None or (version is not None and not safe_version(version)):
        raise Failure(422)
    try:
        start, end = start.astimezone(UTC), end.astimezone(UTC)
    except OverflowError:
        raise Failure(422) from None
    if (
        not timedelta(0) < end - start <= timedelta(days=7)
        or end - start < timedelta(microseconds=12)
        or start < datetime.now(UTC) - timedelta(days=30)
        or end > datetime.now(UTC) + timedelta(minutes=1)
    ):
        raise Failure(422)
    return active, start, end, {"mode": mode, "version": version, "status": status}


Window = Annotated[tuple, Depends(window)]


def _agent_selection(
    selection: Window,
    variant: Literal["V2", "V3"] | None = None,
    release: str | None = None,
    model: str | None = None,
    prompt: str | None = None,
):
    if any(v is not None and not safe_version(v) for v in (release, model, prompt)):
        raise Failure(422)
    env, start, end, filters = selection
    return (
        env,
        start,
        end,
        {**filters, "variant": variant, "release": release, "model": model, "prompt": prompt},
    )


AgentSelection = Annotated[tuple, Depends(_agent_selection)]


def _dashboard(request, actor, selection, loader, action):
    env, start, end, filters = selection
    if loader is agentops and filters.get("status") not in (None, "OK", "DEGRADED"):
        raise Failure(422)
    with request.app.state.database.engine.begin() as conn:
        now = clock(conn)
        result = loader(conn, env, start, end, now, filters)
        if loader is health:
            counters = request.app.state.telemetry.metrics.snapshot()
            result["worker_failures"] = {k: v for k, v in counters.items() if k.endswith("_failures")}
        finish_access(conn, request, actor)
        record(
            conn,
            request,
            actor,
            action,
            rows=result["n"] if "n" in result else result["requests"],
            selection=selection,
        )
        return result


@router.get("/api/v1/admin/monitoring/summary")
def summary(request: Request, actor: Monitor, selection: Window):
    return _dashboard(request, actor, selection, health, "MONITORING_READ")


@router.get("/api/v1/admin/agentops")
def agent(request: Request, actor: Monitor, selection: AgentSelection):
    return _dashboard(request, actor, selection, agentops, "AGENTOPS_READ")


@router.get("/api/v1/admin/llmops")
def llm(request: Request, actor: Monitor, selection: AgentSelection):
    return _dashboard(request, actor, selection, agentops, "LLMOPS_READ")


@router.get(TRACE_BASE)
def search(
    request: Request,
    actor: Monitor,
    selection: Window,
    limit: Limit = 20,
    cursor: str | None = None,
    trace_id: UUID | None = None,
    stage: str | None = None,
    reason: str | None = None,
    route: Literal["SKIP", "VERIFY", "EXPLAIN_ONLY"] | None = None,
    lookup: Literal["MATCH", "MISS", "HINT", "REVOKED", "ERROR", "OFF"] | None = None,
    min_ms: Annotated[int, Query(ge=0, le=3600000)] | None = None,
    guard: bool | None = None,
    before_p1: bool | None = None,
    missing_assessment: bool | None = None,
):
    env, start, end, filters = selection
    if (
        (trace_id and not trace_id.int)
        or (stage and not re.fullmatch("[a-z_]{1,64}", stage))
        or (reason and not re.fullmatch("[A-Z0-9_]{1,64}", reason))
    ):
        raise Failure(422)
    filters.update(
        trace_id=trace_id,
        stage=stage,
        reason=reason,
        route=route,
        lookup=lookup,
        min_ms=min_ms,
        guard=guard,
        before_p1=before_p1,
        missing_assessment=missing_assessment,
    )
    with request.app.state.database.engine.begin() as conn:
        ticket = authorize_ticket(conn, request, actor)

        def load():
            return traces(conn, env, start, end, filters, ticket.root, clock(conn))

        return paginate(
            conn, request, actor, selection, cursor, limit, load, action="TRACE_SEARCH", use="trace"
        )
