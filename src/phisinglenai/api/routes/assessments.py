"""Protected assessment requests. Batch items are independent attempts in input order."""
from typing import Any, Literal, Self
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, Response
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator
from sqlalchemy.exc import SQLAlchemyError

from phisinglenai.persistence import history
from phisinglenai.verification.safety import initial_view

from ..dependencies import Principal, charge, check_active, require_role
from ..errors import Failure
from ..middleware import BASE
from .verification import User, deletion_key

router = APIRouter(prefix=BASE)
user = require_role("USER")


class AnalyzeInput(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    url: str = Field(pattern=r"^https?://[^/?#@\s]+([/?#]|$)", max_length=16384)
    idempotency_key: str = Field(min_length=1, max_length=200)
    html: str | None = None
    snapshot_ref: str | None = Field(default=None, min_length=1)
    include_explanation: bool = False

    @model_validator(mode="after")
    def validate_fields(self) -> Self:
        sources = self.model_fields_set & {"html", "snapshot_ref"}
        if len(sources) > 1 or any(getattr(self, name) is None for name in sources):
            raise ValueError("Expected at most one non-null snapshot source")
        for value in (self.idempotency_key, self.snapshot_ref):
            if value is not None and (not value.strip() or "\0" in value):
                raise ValueError("Invalid key or reference")
        return self


class Batch(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    # Validate entries inside their own trace, so one bad item cannot reject valid siblings.
    items: list[Any] = Field(min_length=1, max_length=100)


def _with_safety(item):
    # Presentation only. Never write a precaution into the immutable result.
    return {**item, "safety": initial_view(item)}


@router.post("/analyze")
def analyze(request: Request, body: AnalyzeInput, principal: Principal = Depends(user)):
    return _with_safety(request.app.state.assessments.analyze(principal, request.state.trace, **body.model_dump()))


@router.get("/assessments/{id}")
def read_assessment(request: Request, id: UUID, principal: Principal = Depends(user)):
    return _with_safety(request.app.state.assessments.get(principal, request.state.trace, id))


def _run_item(request: Request, principal: Principal, index: int, raw: Any) -> dict:
    state = request.app.state
    trace = state.telemetry.start_item(request.state.trace_id, index)
    trace.persist_receipt()
    try:
        # Authorization already charged the first unit. Charge every additional
        # attempt, including malformed entries, before invoking the orchestrator.
        if index:
            with state.database.engine.begin() as conn:
                check_active(conn, principal)
                charge(conn, principal.id, state.settings.requests_per_minute)
        trace.access(True)
        try:
            item = AnalyzeInput.model_validate(raw)
        except ValidationError:
            raise Failure(422) from None
        result = state.assessments.analyze(principal, trace, **item.model_dump())
    except Failure as exc:
        failure = exc
        if exc.status in (401, 403):
            trace.access(False)
    except (SQLAlchemyError, OSError):
        failure = Failure(503)
    except Exception:
        failure = Failure(500)
    else:
        trace.finish(200)
        return {"index": index, "result": _with_safety(result)}
    trace.finish(failure.status, reason_code=failure.code)
    return {"index": index, "error": failure.payload(trace.trace_id)}


@router.post("/analyze/batch")
def analyze_batch(request: Request, body: Batch, principal: Principal = Depends(user)):
    return {"results": [_run_item(request, principal, i, item) for i, item in enumerate(body.items)]}


@router.get("/assessments")
def list_history(request: Request, actor: User, cursor: str | None = Query(None, max_length=100),
                 limit: int = Query(20, ge=1, le=100)):
    return history.page(request.app.state.database, actor, cursor, limit)


@router.delete("/assessments/{id}", status_code=204)
def delete_assessment(request: Request, actor: User, id: UUID):
    state = request.app.state
    history.remove(state.database, actor, request.state.trace, id, deletion_key(request),
                   state.assessments.store)
    return Response(status_code=204)


@router.delete("/assessments", status_code=202)
def delete_history(request: Request, actor: User, confirm: Literal["all"]):
    if request.query_params.multi_items() != [("confirm", "all")]:
        raise Failure(422)
    return history.enqueue(request.app.state.database, actor, request.state.trace, deletion_key(request))


@router.get("/deletions/{id}")
def deletion_progress(request: Request, actor: User, id: UUID):
    return history.progress(request.app.state.database, actor, id)
