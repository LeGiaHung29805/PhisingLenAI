"""Opt-in structured context API. Authentication is supplied by the host, never the JSON body."""
import logging
from collections.abc import Callable
from time import perf_counter
from typing import Annotated, Literal
from uuid import UUID, uuid4

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
import psycopg

from phisinglenai.orchestrator.context import run


class Revision(BaseModel):
    model_config = ConfigDict(extra="forbid")
    revision: int = Field(strict=True, ge=0, le=2147483646)


class Proposal(Revision):
    topic: str = Field(pattern="^[A-Z_]{2,24}$")
    object_key: Literal["A", "B", "C"]
    code: str = Field(pattern="^[A-Z_]{2,32}$")
    retract: bool = Field(default=False, strict=True)


class Confirm(Revision):
    request_id: UUID
    proposal_id: UUID


def create_context_app(connect: Callable, authenticate: Callable[[str], UUID | None]) -> FastAPI:
    """Mount separately so validation failures never echo private input."""
    app = FastAPI(title="Context P0", docs_url=None, redoc_url=None, openapi_url=None)
    path = "/assessments/{assessment}/sessions/{session}/context"

    @app.middleware("http")
    async def observe(request: Request, call_next):
        start = perf_counter()
        # A host boundary can already have allocated the request ID. Never
        # trust an inbound trace header, even in the standalone P0 application.
        trace_id = getattr(request.state, "trace_id", None)
        if not isinstance(trace_id, UUID) or not trace_id.int:
            trace_id = request.state.trace_id = uuid4()
        status = 500
        try:
            response = await call_next(request)
            response.headers["Cache-Control"] = "no-store"
            response.headers["X-Trace-Id"] = str(trace_id)
            status = response.status_code
            return response
        finally:
            logging.getLogger("context.audit").info(
                "context_http", extra={"trace_id": str(trace_id), "status": status,
                                       "route": "LOCAL_ONLY", "elapsed_ms": round((perf_counter()-start)*1000)}
            )

    @app.exception_handler(RequestValidationError)
    async def invalid(_request: Request, _error):
        return JSONResponse({"detail": "invalid_request"}, status_code=422)

    def principal(authorization: Annotated[str | None, Header()] = None):
        scheme, _, token = (authorization or "").partition(" ")
        if scheme.lower() == "bearer" and token and len(token) <= 2048:
            try:
                owner = authenticate(token)
            except (TimeoutError, ConnectionError, psycopg.Error):
                raise HTTPException(503, "authentication_unavailable") from None
            if isinstance(owner, UUID):
                return owner
        raise HTTPException(401, "authentication_required")

    def invoke(operation, assessment, session, owner, body, request):
        trace_id, start = request.state.trace_id, perf_counter()
        try:
            with connect() as db:
                result = run(db, operation, assessment, session, owner, body, trace_id, start)
        except psycopg.Error:
            raise HTTPException(503, "context_unavailable") from None
        return result

    @app.get(path)
    def read(assessment: UUID, session: UUID, request: Request, owner: UUID = Depends(principal)):
        return invoke("READ", assessment, session, owner, None, request)

    @app.post(path + "/proposals", status_code=201)
    def propose(assessment: UUID, session: UUID, body: Proposal, request: Request, owner: UUID = Depends(principal)):
        return invoke("PROPOSE", assessment, session, owner, body, request)

    @app.post(path + "/confirm")
    def confirm(assessment: UUID, session: UUID, body: Confirm, request: Request, owner: UUID = Depends(principal)):
        return invoke("CONFIRM", assessment, session, owner, body, request)

    @app.delete(path)
    def erase(assessment: UUID, session: UUID, body: Revision, request: Request, owner: UUID = Depends(principal)):
        return invoke("DELETE", assessment, session, owner, body, request)

    return app
