"""A11/A12. Fixed UTC-day aggregates, server-held one-use downloads, no public object URL."""

import json
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from typing import Annotated, Literal
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Request, Response
from pydantic import AwareDatetime, Field
from sqlalchemy import text

from phisinglenai.observability.audit import canonical, digest, record
from phisinglenai.observability.reports import report, runs

from ..dependencies import Principal, require_role
from ..errors import Failure
from ..permissions import authorize_ticket, clock, finish_access, mutate, paginate
from .accounts import Command, Limit
from .incidents import Auditor
from .monitoring import Mode, Window

router = APIRouter(prefix="/api/v1/admin")
Analyst = Annotated[Principal, Depends(require_role("ML_ENGINEER", "AUDITOR"))]


class ExportRequest(Command):
    reason: Literal["QUALITY_AUDIT"]
    start: AwareDatetime = Field(strict=False)
    end: AwareDatetime = Field(strict=False)
    mode: Mode | None = None


@router.get("/ml/runs")
def run_cards(request: Request, actor: Analyst, cursor: str | None = None, limit: Limit = 20):
    with request.app.state.database.engine.begin() as conn:
        return paginate(conn, request, actor, {}, cursor, limit, lambda: runs(conn), action="RUN_LIST")


def _closed_days(start, end, now):
    # A movable minute-level cutoff would enable differencing two otherwise
    # publishable cells to isolate one result. Apply the same partitions on screen and in files.
    if (
        not timedelta(0) < end - start <= timedelta(days=7)
        or end > now
        or start < now - timedelta(days=30)
        or start.time() != datetime.min.time()
        or end.time() != datetime.min.time()
    ):
        raise Failure(422)


@router.get("/monitoring/quality")
def quality(request: Request, actor: Analyst, selection: Window):
    env, start, end, filters = selection
    if filters["status"]:
        raise Failure(422)
    with request.app.state.database.engine.begin() as conn:
        now = clock(conn)
        _closed_days(start, end, now)
        result = report(conn, env, start, end, now, mode=filters["mode"], version=filters["version"])
        finish_access(conn, request, actor)
        record(conn, request, actor, "QUALITY_READ", rows=len(result["items"]), selection=selection)
        return result


@router.post("/monitoring/exports", status_code=202)
def prepare(request: Request, actor: Auditor, body: ExportRequest):
    env = request.app.state.settings.env
    with request.app.state.database.engine.begin() as conn:

        def execute():
            now = clock(conn)
            try:
                start, end = body.start.astimezone(UTC), body.end.astimezone(UTC)
            except OverflowError:
                raise Failure(422) from None
            _closed_days(start, end, now)
            aggregate = report(conn, env, start, end, now, mode=body.mode)
            if not aggregate["items"] or aggregate["partial"]:
                raise Failure(409)
            ticket = request.state.ticket
            expiry = min(now + timedelta(minutes=15), ticket.expiry)
            key = uuid4()
            checksum = digest(aggregate)
            conn.execute(
                text("""
                INSERT INTO app.ops_export(id,actor_id,ticket_id,env,digest,payload,created_at,expires_at)
                VALUES (:id,:actor,:ticket,:env,:digest,:data,:now,:expiry)
            """),
                dict(
                    id=key,
                    actor=actor.id,
                    ticket=ticket.id,
                    env=env,
                    digest=checksum,
                    data=canonical(aggregate),
                    now=now,
                    expiry=expiry,
                ),
            )
            request.state.export_rows = len(aggregate["items"])
            return (
                {"export_id": key, "sha256": checksum, "expires_at": expiry, "status": "READY"},
                None,
                checksum,
            )

        return mutate(conn, request, actor, "EXPORT_PREPARE", "QUALITY", body, execute, use="export")


def _owned(conn, request, actor, key, *, lock=False):
    ticket = authorize_ticket(conn, request, actor, use="export")
    params = dict(id=key, actor=actor.id, env=request.app.state.settings.env, ticket=ticket.id)
    result = conn.execute(
        text(
            """
        SELECT payload,digest,expires_at,downloaded_at FROM app.ops_export
         WHERE id=:id AND actor_id=:actor AND env=:env AND ticket_id=:ticket
    """
            + (" FOR UPDATE" if lock else "")
        ),
        params,
    ).first()
    if not result:
        raise Failure(404)
    if result.expires_at <= clock(conn) or result.downloaded_at:
        raise Failure(410)
    if not result.payload or sha256(result.payload.encode()).hexdigest() != result.digest:
        raise Failure(503)
    return result


@router.get("/monitoring/exports/{id}")
def export_status(request: Request, actor: Auditor, id: UUID):
    with request.app.state.database.engine.begin() as conn:
        result = _owned(conn, request, actor, id)
        actor = finish_access(conn, request, actor, use="export")
        record(
            conn,
            request,
            actor,
            "EXPORT_STATUS",
            target=id,
            reason="QUALITY_AUDIT",
            rows=len(json.loads(result.payload)["items"]),
            after=result.digest,
        )
        return {
            "export_id": id,
            "sha256": result.digest,
            "expires_at": result.expires_at,
            "status": "READY",
        }


@router.get("/monitoring/exports/{id}/download")
def download(request: Request, actor: Auditor, id: UUID):
    with request.app.state.database.engine.begin() as conn:
        result = _owned(conn, request, actor, id, lock=True)
        actor = finish_access(conn, request, actor, use="export")
        taken = conn.scalar(
            text("""
            UPDATE app.ops_export SET downloaded_at=clock_timestamp(),payload=''
             WHERE id=:id AND downloaded_at IS NULL AND expires_at>clock_timestamp()
            RETURNING id
        """),
            {"id": id},
        )
        if not taken:
            raise Failure(410)
        record(
            conn,
            request,
            actor,
            "EXPORT_DOWNLOAD",
            target=id,
            reason="QUALITY_AUDIT",
            rows=len(json.loads(result.payload)["items"]),
            after=result.digest,
        )
        return Response(
            content=result.payload,
            media_type="application/json",
            headers={"Content-Disposition": f'attachment; filename="quality-{id}.json"'},
        )
