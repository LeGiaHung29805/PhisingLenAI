"""One redacted attempt per lookup. No search, request payloads or cross-environment joins."""
from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from ..dependencies import Principal, check_active, require_role
from ..errors import Failure
from ..middleware import TRACE_BASE

router = APIRouter()
reader = require_role("SUPPORT", "AUDITOR")


def _stages(events: list[dict]) -> list[dict]:
    # A transaction marker alone is not a healthy trace. Never infer success from missing spans.
    if (not events or events[0]["stage"] != "request_received"
            or events[-1]["stage"] != "request_finished"):
        return []
    start = datetime.fromisoformat(events[0]["occurred_at"])
    stages = []
    for event in events:
        if (not event["attempt_id"] or not event["event_id"]
                or event["attempt_id"] != events[0]["attempt_id"]
                or event["seq"] != len(stages) + 1):
            return []
        # Elapsed time since receipt, not an estimate of the cost of the individual stage.
        elapsed = event["duration_ms"]
        if elapsed is None:
            delta = datetime.fromisoformat(event["occurred_at"]) - start
            elapsed = max(0, round(delta.total_seconds() * 1000))
        if elapsed < 0:
            return []
        stages.append({
            "stage": event["stage"], "status": event["status"], "reason": event["reason_code"],
            "duration_ms": elapsed, "seq": event["seq"], "span_id": event["span_id"],
            "parent_span_id": event["parent_span_id"], "attempt_id": event["attempt_id"],
            "event_id": event["event_id"],
        })
    return stages


@router.get(TRACE_BASE + "/{id}")
def read_trace(request: Request, response: Response, id: UUID, actor: Principal = Depends(reader)):
    if not id.int:
        raise Failure(422)
    state = request.app.state
    try:
        stages = _stages(state.telemetry.lookup(id))
        outcome = "OK" if stages else "MISSING"
    except (RuntimeError, SQLAlchemyError, TypeError, ValueError, KeyError):
        outcome = "ERROR"

    # Recheck after reading. A revoked role or a failed audit commit must block disclosure.
    with state.database.engine.begin() as conn:
        check_active(conn, actor)
        conn.execute(text("""
            INSERT INTO app.audit_event (actor_id, action, resource, reason, trace_id, result)
            VALUES (:actor, 'TRACE_READ', :target, 'SUPPORT_DIAGNOSTIC', :request, :outcome)
        """), {"actor": actor.id, "target": str(id), "request": request.state.trace_id,
               "outcome": outcome})
    if outcome == "ERROR":
        raise Failure(503)
    response.headers["X-Audit-Result"] = outcome
    return {"trace_id": str(id), "stages": stages}
