"""Shared M11 boundaries. Never construct a capability from a client role or token claim."""

import hmac
import re
import secrets
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID, uuid4

from fastapi import Request
from sqlalchemy import text

from phisinglenai.observability.audit import canonical, digest, record

from .dependencies import Principal, check_active
from .errors import Failure

ADMIN_ROLES = ("SUPPORT", "RELEASER", "KB_EDITOR", "KB_REVIEWER", "ML_ENGINEER", "AUDITOR")
PURPOSES = {
    "SUPPORT_CASE": "SUPPORT",
    "INCIDENT": "SUPPORT",
    "AUDIT": "AUDITOR",
    "QUALITY_REVIEW": "AUDITOR",
}
CURSOR = re.compile(r"([a-f0-9]{32})\.([1-9][0-9]{0,3})\.([a-f0-9]{64})")
MAX_ROWS = 2000


@dataclass(frozen=True)
class Ticket:
    id: UUID
    purpose: str
    root: UUID | None
    subject: UUID | None
    expiry: datetime


def _header(request: Request, name: str) -> str:
    values = request.headers.getlist(name)
    if len(values) != 1:
        raise Failure(403)
    return values[0]


def authorize_ticket(conn, request: Request, actor: Principal, *, use="trace") -> Ticket:
    """Read again before disclosing results. Reassignment and revocation invalidate cursors too."""
    purpose = _header(request, "x-access-purpose")
    try:
        code = UUID(_header(request, "x-ticket-ref"))
    except ValueError:
        raise Failure(403) from None
    role = PURPOSES.get(purpose)
    if use == "incident":
        if purpose != "INCIDENT" or actor.role not in {"SUPPORT", "RELEASER"}:
            raise Failure(403)
        role = actor.role
    if not role or (use == "export" and purpose != "AUDIT"):
        raise Failure(403)
    row = conn.execute(
        text("""
        SELECT t.id,t.purpose,t.root_trace_id,t.subject_id,t.expires_at
          FROM app.access_ticket t JOIN app.principal p
            ON p.id=t.actor_id AND p.revision=t.actor_revision
          JOIN app.role_grant g ON g.principal_id=p.id AND g.role=t.actor_role
         WHERE p.id=:actor AND t.env=:env AND t.purpose=:purpose AND t.id=:code
           AND g.role=:role AND p.state='ACTIVE' AND t.revoked_at IS NULL
           AND t.issued_at <= clock_timestamp() AND t.expires_at > clock_timestamp()
         FOR SHARE OF t
    """),
        dict(actor=actor.id, env=request.app.state.settings.env, purpose=purpose, code=code, role=role),
    ).first()
    if row is None:
        raise Failure(403)
    if (use == "subject") != bool(row.subject_id):
        raise Failure(404)
    # With multiple grants, record the actual role of the issued ticket.
    request.state.principal = Principal(actor.id, role)
    request.state.ticket = ticket = Ticket(*row)
    return ticket


def finish_access(conn, request, actor: Principal, *, use=None) -> Principal:
    if use:
        authorize_ticket(conn, request, actor, use=use)
        actor = request.state.principal
    check_active(conn, actor)
    return actor


def clock(conn):
    return conn.scalar(text("SELECT clock_timestamp()"))


def _cursor(key: UUID, offset: int, nonce: bytes) -> str:
    prefix = f"{key.hex}.{offset}"
    return f"{prefix}.{hmac.digest(nonce, prefix.encode(), 'sha256').hex()}"


def paginate(
    conn,
    request: Request,
    actor: Principal,
    selection,
    cursor: str | None,
    limit: int,
    loader: Callable,
    *,
    action: str,
    use=None,
) -> dict:
    """Materialize the redacted projection once, never re-run a moving OFFSET query."""
    now = clock(conn)
    if use:
        authorize_ticket(conn, request, actor, use=use)
        actor = request.state.principal
    rev = conn.scalar(text("SELECT revision FROM app.principal WHERE id=:id"), {"id": actor.id})
    ticket = getattr(request.state, "ticket", None)
    binding = digest(
        [
            request.app.state.settings.env,
            actor.id,
            actor.role,
            rev,
            action,
            limit,
            selection,
            ticket.id if ticket else None,
        ]
    )
    offset, nonce = 0, secrets.token_bytes(32)
    if cursor is not None:
        matched = CURSOR.fullmatch(cursor)
        if not matched:
            raise Failure(422)
        key, offset = UUID(matched[1]), int(matched[2])
        saved = conn.execute(
            text("""
            SELECT payload,as_of,nonce FROM app.ops_snapshot
             WHERE id=:id AND actor_id=:actor AND binding=:binding AND expires_at>clock_timestamp()
        """),
            {"id": key, "actor": actor.id, "binding": binding},
        ).first()
        if not saved or offset % limit or offset >= len(saved.payload["items"]):
            raise Failure(409)
        page, as_of, nonce = saved
        if not hmac.compare_digest(cursor, _cursor(key, offset, nonce)):
            raise Failure(409)
    else:
        key, as_of = uuid4(), now
        page = loader()
        if len(page["items"]) > MAX_ROWS:
            page["partial"] = True
            page["items"] = page["items"][:MAX_ROWS]
        if len(page["items"]) > limit:
            expiry = now + timedelta(minutes=15)
            if ticket:
                expiry = min(expiry, ticket.expiry)
            if action == "TRACE_SEARCH":
                expiry = min(expiry, page["start"] + timedelta(days=30))
            if action == "AUDIT_LIST":
                expiry = min(expiry, page["items"][-1]["created_at"] + timedelta(days=90))
            conn.execute(
                text("""
                INSERT INTO app.ops_snapshot(id,actor_id,binding,payload,as_of,expires_at,nonce)
                VALUES (:id,:actor,:binding,CAST(:page AS jsonb),:now,:expiry,:nonce)
            """),
                {
                    "id": key,
                    "actor": actor.id,
                    "binding": binding,
                    "page": canonical(page),
                    "now": now,
                    "expiry": expiry,
                    "nonce": nonce,
                },
            )
    following = offset + limit
    items = page["items"][offset:following]
    actor = finish_access(conn, request, actor, use=use)
    if conn.scalar(text("SELECT revision FROM app.principal WHERE id=:id"), {"id": actor.id}) != rev:
        raise Failure(403)
    record(conn, request, actor, action, selection=selection, rows=len(items))
    return {
        **page,
        "as_of": as_of,
        "items": items,
        "partial": page.get("partial", False),
        "next_cursor": _cursor(key, following, nonce) if following < len(page["items"]) else None,
    }


def mutate(
    conn, request: Request, actor: Principal, action: str, target, body, execute: Callable, *, use=None
) -> dict:
    """Atomic receipt + mutation + audit. Replays neither mutate nor bypass live access."""
    if not body.idempotency_key.strip():
        raise Failure(422)
    if use:
        authorize_ticket(conn, request, actor, use=use)
        actor = request.state.principal
    key = digest([actor.id, body.idempotency_key])
    ticket = getattr(request.state, "ticket", None)
    rev = conn.scalar(text("SELECT revision FROM app.principal WHERE id=:id"), {"id": actor.id})
    payload = digest(
        [
            action,
            actor.role,
            rev,
            target,
            body.model_dump(exclude={"idempotency_key"}),
            ticket.id if ticket else None,
            request.app.state.settings.env,
        ]
    )
    conn.execute(text("SELECT pg_advisory_xact_lock(hashtextextended(:key,11))"), {"key": key})
    saved = conn.execute(
        text("""
        SELECT payload_hash,response FROM app.ops_receipt WHERE actor_id=:actor AND key_hash=:key
    """),
        dict(actor=actor.id, key=key),
    ).first()
    if saved:
        if saved.payload_hash != payload:
            raise Failure(409)
        actor = finish_access(conn, request, actor, use=use)
        record(conn, request, actor, action, target=target, result="REPLAY", reason=body.reason)
        return saved.response
    result, before, after = execute()
    if conn.scalar(text("SELECT revision FROM app.principal WHERE id=:id"), {"id": actor.id}) != rev:
        raise Failure(403)
    actor = finish_access(conn, request, actor, use=use)
    record(
        conn,
        request,
        actor,
        action,
        target=target,
        reason=body.reason,
        result="COMMITTED",
        before=before,
        after=after,
        selection=payload,
        rows=getattr(request.state, "export_rows", None),
    )
    conn.execute(
        text("""
        INSERT INTO app.ops_receipt(actor_id,key_hash,payload_hash,response)
        VALUES (:actor,:key,:hash,CAST(:response AS jsonb))
    """),
        dict(actor=actor.id, key=key, hash=payload, response=canonical(result)),
    )
    return result
