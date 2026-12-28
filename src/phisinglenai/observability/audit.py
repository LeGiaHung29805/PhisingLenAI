"""Private access audit. The caller owns the transaction that authorizes disclosure."""

import json
from datetime import datetime
from hashlib import sha256
from uuid import UUID

from sqlalchemy import text


def canonical(value) -> str:
    def convert(x):
        return x.isoformat() if isinstance(x, datetime) else str(x)

    return json.dumps(value, default=convert, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value) -> str:
    return sha256(canonical(value).encode()).hexdigest()


def record(
    conn,
    request,
    actor,
    action,
    *,
    target="AGGREGATE",
    result="ALLOW",
    reason="OPERATIONS",
    rows=None,
    selection=None,
    before=None,
    after=None,
):
    ticket = getattr(request.state, "ticket", None)
    conn.execute(
        text("""
        INSERT INTO app.audit_event
            (actor_id,actor_role,action,resource,reason,trace_id,result,env,
             access_purpose,ticket_id,selection_hash,row_count,before_version,after_version)
        VALUES (:actor,:role,:action,:target,:reason,:trace,:result,:env,
                :purpose,:ticket,:selection,:rows,:before,:after)
    """),
        {
            "actor": actor.id,
            "role": actor.role,
            "action": action,
            "target": str(target),
            "reason": reason,
            "trace": request.state.trace_id,
            "result": result,
            "env": request.app.state.settings.env,
            "purpose": ticket.purpose if ticket else None,
            "ticket": ticket.id if ticket else None,
            "rows": rows,
            "selection": digest(selection) if selection is not None else None,
            "before": before,
            "after": after,
        },
    )


def failed(scope, operation: str, status: int) -> None:
    """One independent insert after rejection/rollback. Do not echo query, body or headers."""
    state = scope["state"]
    if state.get("audited") or state.get("failure_audited"):
        return
    state["failure_audited"] = True
    app = scope["app"].state
    actor = state.get("principal")
    ticket = state.get("ticket")
    try:
        with app.database.engine.begin() as conn:
            conn.exec_driver_sql("SET LOCAL lock_timeout='300ms'")
            conn.execute(
                text("""
                INSERT INTO app.audit_event
                  (actor_id,actor_role,action,resource,reason,trace_id,result,env,access_purpose,ticket_id)
                VALUES (:actor,:role,:action,'ADMIN',:reason,:trace,:result,:env,:purpose,:ticket)
            """),
                {
                    "actor": actor.id if actor else state.get("denied_id"),
                    "role": actor.role if actor else None,
                    "action": operation.upper(),
                    "reason": f"HTTP_{status}",
                    "trace": state["trace_id"],
                    "result": "ERROR" if status >= 500 else "DENY",
                    "env": app.settings.env,
                    "purpose": ticket.purpose if ticket else None,
                    "ticket": ticket.id if ticket else None,
                },
            )
    except Exception:
        # Already returning no data. A second failure must be visible outside the database.
        app.telemetry.audit_failed(state["trace_id"])


def issue_ticket(
    conn,
    *,
    actor: UUID,
    role: str,
    env: str,
    purpose: str,
    minutes: int,
    root: UUID | None = None,
    subject: UUID | None = None,
) -> UUID:
    """Migration-owner/identity desk only. There is intentionally no HTTP issuer."""
    from .service import _ENVS

    if env not in _ENVS or not 1 <= minutes <= 1440:
        raise ValueError("Invalid scope or lifetime")
    ticket_id = conn.scalar(
        text("""
        INSERT INTO app.access_ticket
            (actor_id,actor_revision,actor_role,env,purpose,root_trace_id,subject_id,expires_at)
        SELECT p.id,p.revision,g.role,:env,:purpose,:root,:subject,
               statement_timestamp()+make_interval(mins=>CAST(:minutes AS integer))
        FROM app.principal p JOIN app.role_grant g ON g.principal_id=p.id
        WHERE p.id=:actor AND p.state='ACTIVE' AND g.role=:role
        RETURNING id
    """),
        dict(
            actor=actor, role=role, env=env, purpose=purpose, root=root, subject=subject, minutes=minutes
        ),
    )
    if not ticket_id:
        raise ValueError("Inactive account or role")
    conn.execute(
        text("""
        INSERT INTO app.audit_event(action,resource,reason,result,env,ticket_id,access_purpose)
        VALUES ('TICKET_ISSUED','ACCESS','IDENTITY_DESK','COMMITTED',:env,:ticket,:purpose)
    """),
        dict(env=env, ticket=ticket_id, purpose=purpose),
    )
    return ticket_id
