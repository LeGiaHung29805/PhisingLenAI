"""M8 knowledge endpoints. No fetching, automatic approval or publication."""
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request

from phisinglenai.knowledge import service
from phisinglenai.knowledge.contracts import (
    Draft, Identifier, Publish, Review, Revoke, SourceChange, SourceRegistration,
)

from ..dependencies import Principal, require_role
from ..errors import Failure
from ..middleware import BASE

router = APIRouter()
ADMIN = "/api/v1/admin"
KB = ADMIN + "/knowledge"
Editor = Annotated[Principal, Depends(require_role("KB_EDITOR"))]
Reviewer = Annotated[Principal, Depends(require_role("KB_REVIEWER"))]
Releaser = Annotated[Principal, Depends(require_role("RELEASER"))]
SourceReader = Annotated[Principal, Depends(require_role("KB_EDITOR", "RELEASER"))]
Reader = Annotated[Principal, Depends(require_role("KB_EDITOR", "KB_REVIEWER", "RELEASER", "AUDITOR"))]
Limit = Annotated[int, Query(ge=1, le=100)]


@router.get(ADMIN + "/sources")
def sources(request: Request, actor: SourceReader, cursor: UUID | None = None, limit: Limit = 20):
    return service.sources(request.app.state.database, actor, cursor or UUID(int=0), limit)


@router.post(ADMIN + "/sources")
def register(request: Request, actor: Editor, body: SourceRegistration):
    return service.change(request.app.state.database, actor, request.state.trace, "SOURCE_REGISTER", body)


@router.patch(ADMIN + "/sources/{id}")
def source_change(request: Request, actor: Releaser, id: UUID, body: SourceChange):
    return service.change(request.app.state.database, actor, request.state.trace, "SOURCE_CHANGE",
                          body, source_id=id)


@router.post(KB + "/drafts")
def draft(request: Request, actor: Editor, body: Draft):
    return service.change(request.app.state.database, actor, request.state.trace, "KB_DRAFT", body)


@router.get(KB + "/releases")
def releases(request: Request, actor: Reader, cursor: Identifier | None = None, limit: Limit = 20,
             candidate_id: Identifier | None = None):
    if candidate_id and cursor:
        raise Failure(422)
    return service.releases(request.app.state.database, actor, cursor or "", limit, candidate_id)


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
