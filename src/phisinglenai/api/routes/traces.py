"""A03. Ticketed, masked read and comparison, no replay or provider actions."""

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from phisinglenai.observability.audit import record
from phisinglenai.observability.projection import (
    metadata,
    project,
    safe_refs,
    safe_version,
)
from phisinglenai.observability.reconcile import evidence

from ..dependencies import Principal, require_role
from ..errors import Failure
from ..middleware import TRACE_BASE
from ..permissions import authorize_ticket, finish_access

router = APIRouter()
reader = require_role("SUPPORT", "AUDITOR")


def _stages(events: list[dict]) -> list[dict]:
    # A transaction marker alone is not a healthy trace. Never infer success from missing spans.
    if (
        not events
        or events[0]["stage"] != "request_received"
        or events[-1]["stage"] != "request_finished"
    ):
        return []
    start = datetime.fromisoformat(events[0]["occurred_at"])
    stages = []
    for event in events:
        if (
            not event["attempt_id"]
            or not event["event_id"]
            or event["attempt_id"] != events[0]["attempt_id"]
            or event["seq"] != len(stages) + 1
        ):
            return []
        # Elapsed time since receipt, not an estimate of the cost of the individual stage.
        elapsed = event["duration_ms"] if event["stage"] == "request_finished" else None
        if elapsed is None:
            delta = datetime.fromisoformat(event["occurred_at"]) - start
            elapsed = max(0, round(delta.total_seconds() * 1000))
        if elapsed < 0:
            return []
        stages.append(
            {
                "stage": event["stage"],
                "status": event["status"],
                "reason": event["reason_code"],
                "duration_ms": elapsed,
                "seq": event["seq"],
                "span_id": event["span_id"],
                "parent_span_id": event["parent_span_id"],
                "attempt_id": event["attempt_id"],
                "event_id": event["event_id"],
            }
        )
    return stages


def _context(conn, root, env, attempt_id):
    row = (
        conn.execute(
            text("""
        SELECT r.revision,r.turn_count,r.state,r.epoch,r.question_id,r.citations,r.advice_mode,
               l.status,l.sent_count,l.model_version,
               l.prompt_version,l.tokens,l.cost,d.late,d.validated,d.received_at,d.elapsed_ms,
               EXISTS(SELECT FROM app.trace_event t WHERE t.env=:env AND t.schema_version=1
                 AND t.root_trace_id=a.trace_id AND t.stage='llm_sent' AND t.status='OK'
                 AND t.reason_code='ACKNOWLEDGED' AND t.data_redacted='{"operation":"verify_answer"}'::jsonb
               ) AS ack
          FROM app.assessment a
          LEFT JOIN app.verification_session s ON s.assessment_id=a.id
            AND s.state<>'EXPIRED' AND s.expires_at>clock_timestamp()
          LEFT JOIN app.trace_reference r ON r.session_id=s.id AND r.attempt_id=:attempt
            AND r.recorded_at>clock_timestamp()-interval '30 days'
          LEFT JOIN app.llm_reservation l ON l.assessment_id=a.id
          LEFT JOIN app.ops_delivery d ON d.assessment_id=a.id AND d.env=:env
         WHERE a.trace_id=:root AND a.created_at>=clock_timestamp()-interval '30 days'
    """),
            {"root": root, "env": env, "attempt": attempt_id},
        )
        .mappings()
        .first()
    )
    if not row:
        return {}
    result = {"session_state": row["state"], "turn_count": row["turn_count"], "llm_calls": []}
    if row["revision"] is not None:
        result["context_version"] = row["revision"]
        result["decision"] = {
            "epoch": row["epoch"],
            "question": safe_version(row["question_id"]),
            "citations": safe_refs(row["citations"]),
            "mode": safe_version(row["advice_mode"]),
        }
        changes = conn.execute(
            text("""
            SELECT r.revision,r.question_id FROM app.answer_revision r
              JOIN app.verification_session s ON s.id=r.session_id
              JOIN app.assessment a ON a.id=s.assessment_id
             WHERE a.trace_id=:root AND r.revision<=:version ORDER BY r.revision DESC LIMIT 30
        """),
            {"root": root, "version": row["revision"]},
        )
        result["revisions"] = [
            {"revision": r.revision, "question": safe_version(r.question_id)} for r in changes
        ]
    if row["status"]:
        result.update(
            llm_calls=[{"purpose": "EXPLAIN", "status": row["status"], "version": 1}],
            dispatch={
                "committed": bool(row["sent_count"]),
                "evidence": evidence(row),
                "model": safe_version(row["model_version"]),
                "prompt": safe_version(row["prompt_version"]),
                "tokens": row["tokens"],
                "cost": row["cost"],
                "provider_ms": row["elapsed_ms"],
            },
        )
    return result


def _read(request, actor, targets):
    if any(not t.int for t in targets) or len(set(targets)) != len(targets):
        raise Failure(422)
    state = request.app.state
    with state.database.engine.begin() as conn:
        ticket = authorize_ticket(conn, request, actor)
        if ticket.root:
            for target in targets:
                if target != ticket.root and not conn.scalar(
                    text("""
                    SELECT 1 FROM app.trace_event WHERE trace_id=:target AND env=:env
                     AND root_trace_id=:root AND schema_version=1
                     AND occurred_at>=statement_timestamp()-interval '30 days' LIMIT 1
                """),
                    {"target": target, "root": ticket.root, "env": state.settings.env},
                ):
                    raise Failure(404)
    # Release locks and the pool connection during the independent lookup. Recheck below.
    try:
        attempts = [state.telemetry.lookup(t) for t in targets]
        data = []
        with state.database.engine.connect() as conn:
            for target, events in zip(targets, attempts, strict=True):
                value = {"trace_id": str(target), "stages": []}
                if events:
                    root = next((e["root_trace_id"] for e in events if e["root_trace_id"]), str(target))
                    if ticket.root and str(ticket.root) != root:
                        raise Failure(404)
                    meta = metadata(conn, [root])
                    attempt = project(events, meta.get(root))
                    if attempt.entry["complete"]:
                        value["stages"] = _stages(events)
                    value.update(
                        attempt=attempt.entry,
                        events=attempt.events,
                        **_context(conn, root, state.settings.env, attempt.entry["attempt_id"]),
                    )
                data.append(value)
        result = "OK" if all(t["stages"] for t in data) else "MISSING"
    except (RuntimeError, SQLAlchemyError, TypeError, ValueError, KeyError, IndexError, AttributeError):
        result = "ERROR"
    with state.database.engine.begin() as conn:
        actor = finish_access(conn, request, actor, use="trace")
        for target in targets:
            record(
                conn,
                request,
                actor,
                "TRACE_READ" if len(targets) == 1 else "TRACE_COMPARE",
                target=target,
                reason="SUPPORT_DIAGNOSTIC",
                result=result,
            )
    request.state.audited = True
    if result == "ERROR":
        raise Failure(503)
    return data, result


@router.get(TRACE_BASE + "/{id}")
def read_trace(request: Request, response: Response, id: UUID, actor: Principal = Depends(reader)):
    data, outcome = _read(request, actor, [id])
    response.headers["X-Audit-Result"] = outcome
    return data[0]


@router.get("/api/v1/admin/monitoring/compare")
def compare(
    request: Request, response: Response, left: UUID, right: UUID, actor: Principal = Depends(reader)
):
    data, outcome = _read(request, actor, [left, right])
    response.headers["X-Audit-Result"] = outcome
    return {"items": data}
