"""In-app notifications, reviewed containment and independent closure. Never re-run inference."""

import re
from datetime import UTC, datetime, timedelta
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from pydantic import Field
from sqlalchemy import text

from phisinglenai.observability.audit import record
from phisinglenai.observability.queries import freshness

from ..dependencies import Principal, check_active, require_role
from ..errors import Failure
from ..permissions import clock, mutate, paginate
from .accounts import Command, Limit, Releaser

router = APIRouter()
Reader = Annotated[Principal, Depends(require_role("SUPPORT", "AUDITOR", "RELEASER"))]
Responder = Annotated[Principal, Depends(require_role("SUPPORT", "RELEASER"))]
Auditor = Annotated[Principal, Depends(require_role("AUDITOR"))]
INCIDENT = """SELECT id,rule,version,severity,owner_role,state,revision,first_seen,last_seen,
                       occurrences,checked_at,healthy_windows,observed,sample,evidence_id,resolved_at,
                       coalesce((SELECT jsonb_agg(to_jsonb(step) ORDER BY step.revision)
                           FROM (SELECT revision,state,reason,changed_at,trace_id,evidence_id FROM app.ops_transition
                                  WHERE incident_id=i.id ORDER BY revision DESC LIMIT 20) step),
                           '[]'::jsonb) AS history
                  FROM app.ops_incident i WHERE env=:env"""


class Transition(Command):
    expected_revision: int = Field(ge=0, lt=2147483647)
    state: Literal["ACKNOWLEDGED", "MITIGATED", "RESOLVED"]
    reason: Literal["INVESTIGATING", "ISOLATED", "ROLLED_BACK", "REPAIRED", "VERIFIED"]
    evidence_id: UUID | None = Field(default=None, strict=False)


class Control(Command):
    expected_revision: int = Field(ge=0, lt=2147483647)
    component: Literal["RAG", "EXPLAIN"]
    enabled: bool
    reason: Literal["INCIDENT", "BUDGET", "SECURITY_REVIEW", "SMOKE_VERIFIED"]
    evidence_id: UUID | None = Field(default=None, strict=False)


def _control(conn, env):
    row = (
        conn.execute(
            text("""
        SELECT revision,rag_enabled,explain_enabled,updated_at FROM app.ops_control WHERE env=:env
    """),
            {"env": env},
        )
        .mappings()
        .first()
    )
    return (
        dict(row)
        if row
        else {"revision": 0, "rag_enabled": True, "explain_enabled": True, "updated_at": None}
    )


@router.get("/api/v1/admin/monitoring/controls")
def controls(request: Request, actor: Reader):
    env = request.app.state.settings.env
    with request.app.state.database.engine.begin() as conn:
        result = _control(conn, env)
        check_active(conn, actor)
        record(conn, request, actor, "CONTROLS_READ")
        return result


# Only present mitigations that can actually be verified for this rule.
_COMPONENT = {
    "LOOKUP_ERROR": "RAG",
    "REVOKED_SOURCE_USED": "RAG",
    "EVIDENCE_MISMATCH": "RAG",
    "LLM_TIMEOUT": "EXPLAIN",
    "COST_UNKNOWN": "EXPLAIN",
    "DAILY_BUDGET": "EXPLAIN",
    "DUPLICATE_DISPATCH": "EXPLAIN",
    "P95_B1": "MODEL_B1",
    "P95_B3": "MODEL_B3",
    "DEGRADED_INCREASE": "MODEL_B3",
}


def _mitigations(rule):
    component = _COMPONENT.get(rule)
    allowed = {}
    if component in {"RAG", "EXPLAIN"}:
        allowed["ISOLATED"] = ["OPS_ISOLATE", "KB_REVOKE"] if component == "RAG" else ["OPS_ISOLATE"]
    if component == "RAG":
        allowed["ROLLED_BACK"] = ["KB_ROLLBACK"]
    if component in {"MODEL_B1", "MODEL_B3"}:
        allowed["ROLLED_BACK"] = ["MODEL_ROLLBACK"]
    allowed["REPAIRED"] = ["OPS_REPAIR"]
    return allowed


def _present(row):
    return dict(row, mitigation_reasons=list(_mitigations(row["rule"])))


def _proof(conn, env, ref, start, actions, actor, *, rule=None, incident=None):
    if not ref or not actions:
        raise Failure(409)
    args = dict(
        env=env,
        ref=ref,
        start=start,
        actions=actions,
        component=_COMPONENT.get(rule),
        actor=actor.id,
        incident=incident,
    )
    if actions[0] in {"OPS_REPAIR", "SMOKE_RAG", "SMOKE_EXPLAIN", "RESOLUTION_CHECK"}:
        # Only a separate, still-authorized reviewer can attest an external record.
        # A generic audit insert from the application is not a valid sign-off.
        verified = conn.scalar(
            text("""
            SELECT 1 FROM app.ops_attestation v
              JOIN app.principal p ON p.id=v.reviewer_id AND p.revision=v.reviewer_revision
              JOIN app.role_grant g ON g.principal_id=p.id AND g.role='AUDITOR'
              JOIN app.audit_projection a ON a.trace_id=v.trace_id AND a.env=v.env
             WHERE v.trace_id=:ref AND v.env=:env AND v.action=ANY(:actions)
               AND v.incident_id IS NOT DISTINCT FROM CAST(:incident AS uuid)
               AND p.state='ACTIVE' AND p.id<>:actor
               AND a.created_at>=:start AND a.result='COMMITTED' AND a.action=v.action
               AND a.actor_role='AUDITOR' AND a.after_version=v.sha256 FOR SHARE OF p,g
        """),
            args,
        )
    else:
        verified = conn.scalar(
            text("""
            SELECT 1 FROM app.audit_projection a WHERE a.trace_id=:ref AND a.env=:env
             AND a.result='COMMITTED' AND a.created_at>=:start AND a.action=ANY(:actions)
             AND a.actor_role='RELEASER' AND CASE a.action
               WHEN 'OPS_ISOLATE' THEN a.component=:component AND EXISTS (
                   SELECT FROM app.ops_control c WHERE c.env=a.env
                      AND CASE a.component WHEN 'RAG' THEN NOT c.rag_enabled ELSE NOT c.explain_enabled END)
               WHEN 'MODEL_ROLLBACK' THEN a.component=:component AND EXISTS (
                   SELECT FROM app.deployment d JOIN app.model_bundle b ON d.bundle_id=b.id
                    WHERE d.scope=a.component
                      AND a.after_version=b.id || '@' || b.artifact_hash || '@' || d.revision)
               WHEN 'KB_ROLLBACK' THEN a.after_version=(SELECT version FROM app.knowledge_pointer)
               WHEN 'KB_REVOKE' THEN true
               ELSE false END
        """),
            args,
        )
    if not verified:
        raise Failure(409)


@router.post("/api/v1/admin/monitoring/controls")
def isolate(request: Request, actor: Releaser, body: Control):
    env = request.app.state.settings.env
    with request.app.state.database.engine.begin() as conn:

        def execute():
            conn.execute(
                text("SELECT pg_advisory_xact_lock(hashtextextended(:env,11026))"), {"env": env}
            )
            previous = _control(conn, env)
            field = "rag_enabled" if body.component == "RAG" else "explain_enabled"
            if previous["revision"] != body.expected_revision or previous[field] == body.enabled:
                raise Failure(409)
            if body.enabled:
                if body.reason != "SMOKE_VERIFIED":
                    raise Failure(422)
                _proof(
                    conn,
                    env,
                    body.evidence_id,
                    previous["updated_at"],
                    ["SMOKE_" + body.component],
                    actor,
                )
            elif body.reason == "SMOKE_VERIFIED" or body.evidence_id:
                raise Failure(422)
            next_control = {**previous, field: body.enabled, "env": env}
            conn.execute(
                text("""
                INSERT INTO app.ops_control AS c(env,revision,rag_enabled,explain_enabled)
                VALUES (:env,1,:rag_enabled,:explain_enabled)
                ON CONFLICT (env) DO UPDATE SET revision=c.revision+1,rag_enabled=:rag_enabled,
                    explain_enabled=:explain_enabled,updated_at=clock_timestamp()
            """),
                next_control,
            )
            return _control(conn, env), str(previous["revision"]), str(previous["revision"] + 1)

        action = "OPS_RESTORE" if body.enabled else "OPS_ISOLATE"
        return mutate(conn, request, actor, action, body.component, body, execute, use="incident")


@router.get("/api/v1/admin/monitoring/incidents")
def incidents(
    request: Request,
    actor: Reader,
    cursor: str | None = None,
    limit: Limit = 20,
    state: Literal["OPEN", "ACKNOWLEDGED", "MITIGATED", "RESOLVED"] | None = None,
    severity: Literal["P0", "P1", "P2"] | None = None,
    version: Annotated[str, Query(pattern=r"^[a-zA-Z0-9_.-]{1,80}$")] | None = None,
):
    env = request.app.state.settings.env
    with request.app.state.database.engine.begin() as conn:

        def load():
            overview = freshness(conn, env, clock(conn))
            rows = [
                _present(r)
                for r in conn.execute(
                    text(
                        INCIDENT
                        + """
                AND (CAST(:state AS text) IS NULL OR state=:state)
                AND (CAST(:severity AS text) IS NULL OR severity=:severity)
                AND (CAST(:version AS text) IS NULL OR version=:version)
                ORDER BY (state='RESOLVED'),severity,last_seen DESC,id DESC LIMIT 2001
            """
                    ),
                    {"env": env, "state": state, "severity": severity, "version": version},
                ).mappings()
            ]
            signals = [
                dict(r)
                for r in conn.execute(
                    text("""
                SELECT rule,version,severity,status,observed,sample,assessed_at
                  FROM app.ops_signal WHERE env=:env ORDER BY severity,rule LIMIT 100
            """),
                    {"env": env},
                ).mappings()
            ]
            return {**overview, "items": rows, "signals": signals}

        return paginate(
            conn,
            request,
            actor,
            {"state": state, "severity": severity, "version": version},
            cursor,
            limit,
            load,
            action="INCIDENT_LIST",
        )


@router.post("/api/v1/admin/monitoring/incidents/{id}/transition")
def transition(request: Request, actor: Responder, id: UUID, body: Transition):
    env = request.app.state.settings.env
    prior, role, reasons = {
        "ACKNOWLEDGED": ("OPEN", "SUPPORT", {"INVESTIGATING"}),
        "MITIGATED": ("ACKNOWLEDGED", "RELEASER", {"ISOLATED", "ROLLED_BACK", "REPAIRED"}),
        "RESOLVED": ("MITIGATED", "RELEASER", {"VERIFIED"}),
    }[body.state]
    actor = Principal(actor.id, role)
    request.state.principal = actor
    if (
        body.reason not in reasons
        or (body.state == "ACKNOWLEDGED" and body.evidence_id)
        or (body.state == "MITIGATED" and not body.evidence_id)
    ):
        raise Failure(422)
    with request.app.state.database.engine.begin() as conn:
        check_active(conn, actor)

        def execute():
            params = {"env": env, "id": id}
            row = (
                conn.execute(
                    text("""
                SELECT * FROM app.ops_incident WHERE env=:env AND id=:id FOR UPDATE
            """),
                    params,
                )
                .mappings()
                .first()
            )
            if not row:
                raise Failure(404)
            if row["revision"] != body.expected_revision or row["state"] != prior:
                raise Failure(409)
            now = clock(conn)
            if body.state == "MITIGATED":
                actions = _mitigations(row["rule"]).get(body.reason)
                _proof(
                    conn,
                    env,
                    body.evidence_id,
                    row["last_seen"],
                    actions,
                    actor,
                    rule=row["rule"],
                    incident=id,
                )
            if body.state == "RESOLVED":
                if row["severity"] == "P0" and actor.id in (row["acknowledged_by"], row["mitigated_by"]):
                    raise Failure(403)
                health = freshness(conn, env, now)
                if (
                    row["healthy_windows"] < 2
                    or now - row["checked_at"] > timedelta(minutes=5)
                    or not row["evidence_id"]
                    or health["stale"]
                    or health["collector_partial"]
                ):
                    raise Failure(409)
                if row["severity"] in {"P0", "P1"}:
                    mitigated = conn.scalar(
                        text("""
                        SELECT changed_at FROM app.ops_transition
                         WHERE incident_id=:id AND revision=:rev AND state='MITIGATED'
                    """),
                        dict(id=id, rev=row["revision"]),
                    )
                    if not mitigated:
                        raise Failure(409)
                    _proof(
                        conn, env, body.evidence_id, mitigated, ["RESOLUTION_CHECK"], actor, incident=id
                    )
                elif body.evidence_id:
                    raise Failure(422)
            params.update(
                now=now,
                state=body.state,
                ref=body.evidence_id,
                actor=actor.id,
                reason=body.reason,
                trace=request.state.trace_id,
            )
            conn.execute(
                text("""
                UPDATE app.ops_incident SET state=:state,revision=revision+1,
                   acknowledged_by=CASE WHEN :state='ACKNOWLEDGED' THEN :actor ELSE acknowledged_by END,
                   mitigated_by=CASE WHEN :state='MITIGATED' THEN :actor ELSE mitigated_by END,
                   evidence_id=coalesce(:ref,evidence_id),
                   resolved_at=CASE WHEN :state='RESOLVED' THEN :now ELSE NULL END
                 WHERE id=:id AND env=:env
            """),
                params,
            )
            conn.execute(
                text("""
                INSERT INTO app.ops_transition(incident_id,revision,state,reason,changed_at,trace_id,evidence_id)
                SELECT id,revision,state,:reason,:now,:trace,:ref FROM app.ops_incident WHERE id=:id
            """),
                params,
            )
            result = _present(conn.execute(text(INCIDENT + " AND id=:id"), params).mappings().one())
            return result, prior, body.state

        return mutate(conn, request, actor, "INCIDENT_TRANSITION", id, body, execute, use="incident")


AuditRef = Annotated[str, Query(pattern=r"^[0-9a-f]{24}$")]


@router.get("/api/v1/admin/audit-events")
def audit(
    request: Request,
    actor: Auditor,
    limit: Limit = 20,
    cursor: str | None = None,
    result: Literal["ALLOW", "DENY", "OK", "MISSING", "ERROR", "REPLAY", "COMMITTED"] | None = None,
    start: Annotated[datetime | None, Query(alias="from")] = None,
    end: Annotated[datetime | None, Query(alias="to")] = None,
    action: Annotated[str, Query(pattern=r"^[A-Z][A-Z_0-9]{1,63}$")] | None = None,
    actor_ref: AuditRef | None = None,
    resource_ref: AuditRef | None = None,
    trace_id: UUID | None = None,
):
    env = request.app.state.settings.env
    if (start is None) != (end is None):
        raise Failure(422)
    if start is not None:
        if not start.tzinfo or not end.tzinfo:
            raise Failure(422)
        try:
            start, end = start.astimezone(UTC), end.astimezone(UTC)
        except OverflowError:
            raise Failure(422) from None
        now = datetime.now(UTC)
        if (
            not timedelta(0) < end - start <= timedelta(days=7)
            or start < now - timedelta(days=90)
            or end > now + timedelta(minutes=1)
        ):
            raise Failure(422)
    filters = {
        "start": start,
        "end": end,
        "result": result,
        "action": action,
        "actor": actor_ref,
        "resource": resource_ref,
        "trace": trace_id,
    }
    with request.app.state.database.engine.begin() as conn:

        def load():
            rows = conn.execute(
                text("""
                SELECT created_at,action,actor_role,access_purpose,reason,result,trace_id,row_count,
                       component,before_version,after_version,actor_ref,resource_ref
                  FROM app.audit_projection WHERE env=:env
                   AND created_at>=coalesce(CAST(:start AS timestamptz),statement_timestamp()-interval '24 hours')
                   AND created_at<coalesce(CAST(:end AS timestamptz),statement_timestamp())
                   AND (CAST(:result AS text) IS NULL OR result=:result)
                   AND (CAST(:action AS text) IS NULL OR action=:action)
                   AND (CAST(:actor AS text) IS NULL OR actor_ref=:actor)
                   AND (CAST(:resource AS text) IS NULL OR resource_ref=:resource)
                   AND (CAST(:trace AS uuid) IS NULL OR trace_id=:trace)
                 ORDER BY created_at DESC,id DESC LIMIT 2001
            """),
                {"env": env, **filters},
            ).mappings()

            def mask(k, v):
                if k in {"action", "reason", "actor_role", "result", "access_purpose"} and v is not None:
                    return v if re.fullmatch("[A-Z][A-Z_0-9]{1,63}", v) else "REDACTED"
                return v

            return {"items": [{k: mask(k, v) for k, v in r.items()} for r in rows]}

        return paginate(
            conn, request, actor, filters, cursor, limit, load, action="AUDIT_LIST", use="export"
        )
