"""A02 and A06. No identity-provider subjects or user comments in admin responses."""

import re
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import text

from phisinglenai.observability.audit import record

from ..dependencies import Principal, change_principal, check_active, require_role
from ..errors import Failure
from ..permissions import ADMIN_ROLES, authorize_ticket, mutate, paginate

router = APIRouter(prefix="/api/v1/admin")
Operator = Annotated[Principal, Depends(require_role(*ADMIN_ROLES))]
Viewer = Annotated[Principal, Depends(require_role("RELEASER", "SUPPORT"))]
Releaser = Annotated[Principal, Depends(require_role("RELEASER"))]
Reviewer = Annotated[Principal, Depends(require_role("SUPPORT", "KB_REVIEWER"))]
Limit = Annotated[int, Query(ge=1, le=100)]
State = Literal["PENDING", "REVIEWED", "REJECTED"]
Role = Literal["USER", "KB_EDITOR", "KB_REVIEWER", "RELEASER", "SUPPORT", "AUDITOR", "ML_ENGINEER"]


class Command(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    idempotency_key: str = Field(min_length=1, max_length=200)


class Change(Command):
    expected_revision: int = Field(ge=0, lt=2147483647)
    reason: Literal["TEAM_CHANGE", "REVIEWED", "ACCESS_REVOKED", "SECURITY_REVIEW", "ACCOUNT_RECOVERY"]


class ChangeState(Change):
    state: Literal["ACTIVE", "DISABLED"]


class ChangeRoles(Change):
    roles: list[Role] = Field(min_length=1, max_length=7)

    @field_validator("roles")
    @classmethod
    def ordered(cls, values):
        if len(set(values)) != len(values):
            raise ValueError("Roles must be unique")
        return sorted(values)


class FeedbackReview(Command):
    decision: Literal["REVIEWED", "REJECTED"]
    reason: Literal["REVIEWED", "DUPLICATE", "OUT_OF_SCOPE", "INSUFFICIENT_EVIDENCE"]


@router.get("/access")
def access(request: Request, actor: Operator):
    with request.app.state.database.engine.begin() as conn:
        check_active(conn, actor)
        row = conn.execute(
            text("""
            SELECT p.revision,array_agg(g.role ORDER BY g.role) AS roles
              FROM app.principal p JOIN app.role_grant g ON g.principal_id=p.id
             WHERE p.id=:id AND p.state='ACTIVE' GROUP BY p.revision
        """),
            {"id": actor.id},
        ).one()
        record(conn, request, actor, "ADMIN_ACCESS")
        return {"roles": row.roles, "revision": row.revision, "env": request.app.state.settings.env}


def _users(conn, actor, search):
    rows = conn.execute(
        text("""
        SELECT p.id,p.state,p.revision,
               ARRAY(SELECT role FROM app.role_grant WHERE principal_id=p.id ORDER BY role) AS roles,
               r.roles AS proposed,r.proposer_id
          FROM app.principal p LEFT JOIN app.releaser_proposal r
            ON r.target_id=p.id AND r.target_revision=p.revision AND r.expires_at>clock_timestamp()
         WHERE CAST(:search AS uuid) IS NULL OR p.id=:search
         ORDER BY p.created_at DESC,p.id DESC LIMIT 2001
    """),
        {"search": search},
    )
    return [
        {
            "id": row.id,
            "subject_masked": "•••• " + row.id.hex[-8:],
            "state": row.state,
            "roles": row.roles,
            "revision": row.revision,
            "self": row.id == actor.id,
            "proposal": row.proposed if actor.role == "RELEASER" else None,
            "can_approve": bool(
                row.proposed
                and row.proposer_id != actor.id
                and row.id != actor.id
                and actor.role == "RELEASER"
            ),
        }
        for row in rows
    ]


@router.get("/users")
def users(
    request: Request,
    actor: Viewer,
    search: UUID | None = None,
    cursor: str | None = None,
    limit: Limit = 20,
):
    with request.app.state.database.engine.begin() as conn:
        use = None
        if actor.role == "SUPPORT":
            use = "subject"
            ticket = authorize_ticket(conn, request, actor, use=use)
            if not search:
                raise Failure(422)
            if ticket.subject != search:
                raise Failure(404)
        return paginate(
            conn,
            request,
            actor,
            {"search": search},
            cursor,
            limit,
            lambda: {"items": _users(conn, actor, search)},
            action="USER_LIST",
            use=use,
        )


def _edit(request, actor, target, body, action):
    with request.app.state.database.engine.begin() as conn:

        def execute():
            if action == "ROLE_PROPOSAL":
                version = conn.scalar(
                    text("""
                    SELECT app.propose_releaser(:actor,:target,:revision,CAST(:roles AS text[]))
                """),
                    dict(
                        actor=actor.id, target=target, revision=body.expected_revision, roles=body.roles
                    ),
                )
                if version < 0:
                    raise Failure(-version)
            else:
                desired = (
                    {"state": body.state} if isinstance(body, ChangeState) else {"roles": body.roles}
                )
                conn.execute(
                    text(
                        "SELECT set_config('pla.environment',:env,true),set_config('pla.actor_role',:role,true)"
                    ),
                    {"env": request.app.state.settings.env, "role": actor.role},
                )
                version = change_principal(
                    conn,
                    actor,
                    target,
                    body.expected_revision,
                    body.reason,
                    request.state.trace_id,
                    **desired,
                )
            row = _users(conn, actor, target)[0]
            after = ",".join(body.roles) if action == "ROLE_PROPOSAL" else str(version)
            return row, str(body.expected_revision), after

        return mutate(conn, request, actor, action, target, body, execute)


@router.patch("/users/{id}/state")
def change_state(request: Request, actor: Releaser, id: UUID, body: ChangeState):
    return _edit(request, actor, id, body, "ADMIN_STATE")


@router.put("/users/{id}/roles")
def change_roles(request: Request, actor: Releaser, id: UUID, body: ChangeRoles):
    return _edit(request, actor, id, body, "ADMIN_ROLES")


@router.post("/users/{id}/proposals")
def propose_roles(request: Request, actor: Releaser, id: UUID, body: ChangeRoles):
    return _edit(request, actor, id, body, "ROLE_PROPOSAL")


def _feedback(conn, state=None, item=None):
    rows = conn.execute(
        text("""
        SELECT id,kind,target,state,created_at FROM app.feedback
         WHERE (CAST(:state AS text) IS NULL OR state=:state)
           AND (CAST(:item AS uuid) IS NULL OR id=:item)
         ORDER BY created_at DESC,id DESC LIMIT 2001
    """),
        {"state": state, "item": item},
    ).mappings()
    allowed = r"ASSESSMENT|ADVICE|QUESTION|EVIDENCE|E[0-9]{2,6}|QUESTION:[A-Za-z0-9_-]{1,64}"
    return [
        {**r, "target": r["target"] if re.fullmatch(allowed, r["target"]) else "REDACTED"} for r in rows
    ]


@router.get("/feedback")
def feedback(
    request: Request,
    actor: Reviewer,
    state: State | None = None,
    cursor: str | None = None,
    limit: Limit = 20,
):
    with request.app.state.database.engine.begin() as conn:
        return paginate(
            conn,
            request,
            actor,
            {"state": state},
            cursor,
            limit,
            lambda: {"items": _feedback(conn, state)},
            action="FEEDBACK_LIST",
        )


@router.post("/feedback/{id}/review")
def review(request: Request, actor: Reviewer, id: UUID, body: FeedbackReview):
    if (body.decision == "REVIEWED") != (body.reason == "REVIEWED"):
        raise Failure(422)
    with request.app.state.database.engine.begin() as conn:

        def execute():
            code = conn.scalar(
                text("SELECT app.review_feedback(:actor,:id,:decision)"),
                dict(actor=actor.id, id=id, decision=body.decision),
            )
            if code < 0:
                raise Failure(-code)
            return _feedback(conn, item=id)[0], "PENDING", body.decision

        return mutate(conn, request, actor, "FEEDBACK_REVIEW", id, body, execute)
