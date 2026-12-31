"""M8 knowledge endpoints. No fetching, automatic approval or publication."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request

from phisinglenai.knowledge import collection, context_cards, service
from phisinglenai.knowledge.contracts import (
    Draft,
    Identifier,
    Publish,
    Review,
    Revoke,
    SourceChange,
    SourceRegistration,
)
from phisinglenai.observability.audit import record
from phisinglenai.observability.reports import knowledge_gaps

from ..dependencies import Principal, check_active, require_role
from ..errors import Failure
from ..middleware import BASE
from ..permissions import clock, mutate

router = APIRouter()
ADMIN = "/api/v1/admin"
KB = ADMIN + "/knowledge"
Editor = Annotated[Principal, Depends(require_role("KB_EDITOR"))]
Reviewer = Annotated[Principal, Depends(require_role("KB_REVIEWER"))]
Releaser = Annotated[Principal, Depends(require_role("RELEASER"))]
SourceReader = Annotated[Principal, Depends(require_role("KB_EDITOR", "KB_REVIEWER", "RELEASER"))]
_history = require_role("KB_EDITOR", "KB_REVIEWER", "RELEASER", "AUDITOR")
_content = require_role("KB_EDITOR", "KB_REVIEWER", "RELEASER")


def _release_reader(request: Request) -> Principal:
    # Select the grant required by this disclosure before fetching any KB content.
    # A second KB grant still works for a principal who also audits.
    reader = _content if "candidate_id" in request.query_params else _history
    return reader(request)


Reader = Annotated[Principal, Depends(_release_reader)]
Limit = Annotated[int, Query(ge=1, le=100)]


def _disclose(request, actor, action, result, *, target="AGGREGATE"):
    with request.app.state.database.engine.begin() as conn:
        check_active(conn, actor)
        record(conn, request, actor, action, rows=len(result["items"]), target=target)
    return result


@router.get(KB + "/gaps")
def gaps(request: Request, actor: SourceReader):
    with request.app.state.database.engine.begin() as conn:
        result = knowledge_gaps(conn, request.app.state.settings.env, clock(conn))
        check_active(conn, actor)
        record(
            conn,
            request,
            actor,
            "KNOWLEDGE_GAPS",
            rows=len(result["items"]),
            selection=[result["start"], result["end"]],
        )
        return result


@router.get(ADMIN + "/sources")
def sources(request: Request, actor: SourceReader, cursor: UUID | None = None, limit: Limit = 20):
    result = service.sources(request.app.state.database, actor, cursor or UUID(int=0), limit)
    return _disclose(request, actor, "SOURCE_LIST", result)


@router.post(ADMIN + "/sources")
def register(request: Request, actor: Editor, body: SourceRegistration):
    return service.change(
        request.app.state.database, actor, request.state.trace, "SOURCE_REGISTER", body
    )


@router.patch(ADMIN + "/sources/{id}")
def source_change(request: Request, actor: Releaser, id: UUID, body: SourceChange):
    return service.change(
        request.app.state.database, actor, request.state.trace, "SOURCE_CHANGE", body, source_id=id
    )


@router.post(KB + "/drafts")
def draft(request: Request, actor: Editor, body: Draft):
    return service.change(request.app.state.database, actor, request.state.trace, "KB_DRAFT", body)


@router.get(KB + "/releases")
def releases(
    request: Request,
    actor: Reader,
    cursor: Identifier | None = None,
    limit: Limit = 20,
    candidate_id: Identifier | None = None,
):
    if candidate_id and cursor:
        raise Failure(422)
    result = service.releases(request.app.state.database, actor, cursor or "", limit, candidate_id)
    if candidate_id:
        return _disclose(request, actor, "RELEASE_READ", result, target=candidate_id)
    return _disclose(request, actor, "RELEASE_LIST", result)


@router.post(KB + "/review")
def review(request: Request, actor: Reviewer, body: Review):
    return service.change(request.app.state.database, actor, request.state.trace, "KB_REVIEW", body)


@router.post(KB + "/publish")
def publish(request: Request, actor: Releaser, body: Publish):
    return service.change(request.app.state.database, actor, request.state.trace, "KB_PUBLISH", body)


@router.post(KB + "/revoke")
def revoke(request: Request, actor: Releaser, body: Revoke):
    return service.change(request.app.state.database, actor, request.state.trace, "KB_REVOKE", body)


@router.get(BASE + "/releases/current")
def current(request: Request, actor: Principal = Depends(require_role("USER"))):
    return service.current(request.app.state.database, actor)


CardReader = Annotated[Principal, Depends(require_role("KB_REVIEWER", "RELEASER"))]
JOBS = ADMIN + "/collection/jobs"


@router.get("/api/v1/context/cards")
def read_cards(request: Request, actor: CardReader):
    with request.app.state.database.engine.begin() as conn:
        check_active(conn, actor)
        result = context_cards.cards(conn)
        record(conn, request, actor, "CARD_LIST", rows=len(result))
        return result


@router.post("/api/v1/context/decision")
def decide_card(request: Request, actor: CardReader, body: context_cards.Decision):
    role = "KB_REVIEWER" if body.action in ("approve", "reject") else "RELEASER"
    actor = Principal(actor.id, role)
    with request.app.state.database.engine.begin() as conn:
        conn.exec_driver_sql("SET LOCAL lock_timeout='2s'")
        check_active(conn, actor)
        request.state.principal = actor
        context_cards.require_visible(conn, body.card_id)
        return mutate(
            conn, request, actor, "CARD_" + body.action.upper(), body.card_id, body,
            lambda: context_cards.decide(conn, actor, body),
        )


@router.get(JOBS)
def read_jobs(request: Request, actor: Releaser, cursor: UUID | None = None, limit: Limit = 20):
    with request.app.state.database.engine.begin() as conn:
        check_active(conn, actor)
        result = collection.jobs(conn, cursor, limit)
        record(conn, request, actor, "JOB_LIST", rows=len(result["items"]))
        return result


def _job(request, actor, body, job=None):
    with request.app.state.database.engine.begin() as conn:
        conn.exec_driver_sql("SET LOCAL lock_timeout='2s'")
        check_active(conn, actor)
        return mutate(
            conn, request, actor, "JOB_STOP" if job else "JOB_CREATE", job or body.source_id, body,
            lambda: collection.command(conn, actor, body, job),
        )


@router.post(JOBS)
def queue_job(request: Request, actor: Releaser, body: collection.NewJob):
    return _job(request, actor, body)


@router.post(JOBS + "/{id}/stop")
def stop_job(request: Request, actor: Releaser, id: UUID, body: collection.StopJob):
    return _job(request, actor, body, id)
