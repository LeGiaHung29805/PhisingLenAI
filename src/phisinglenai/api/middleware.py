"""Allocate the trace and enforce a body bound before FastAPI parses anything."""
import re

from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import Headers, MutableHeaders
from starlette.exceptions import HTTPException
from starlette.types import ASGIApp, Receive, Scope, Send

from .errors import Failure, MESSAGES

BASE = "/api/v1/phishing"
TRACE_BASE = "/api/v1/admin/monitoring/traces"
_TRACE_PATH = re.compile(TRACE_BASE + "/[^/]+")
ROUTES = {
    ("GET", "/api/v1/admin/models"): "read_models",
    ("POST", "/api/v1/admin/models/promote"): "promote_model",
    ("POST", "/api/v1/admin/rollback"): "rollback_model",
    ("GET", BASE + "/health"): "health",
    ("GET", BASE + "/ready"): "ready",
    ("POST", BASE + "/analyze"): "analyze",
    ("POST", BASE + "/analyze/batch"): "analyze_batch",
}
_ASSESSMENT_PATH = re.compile(BASE + "/assessments/[^/]+")


async def handle_failure(request, exc):
    if isinstance(exc, RequestValidationError):
        exc = Failure(422)
    elif isinstance(exc, HTTPException):
        exc = Failure(exc.status_code if exc.status_code in MESSAGES else 500)
    request.state.reason = exc.code
    return exc.response(request.state.trace_id)


async def bounded(scope: Scope, receive: Receive, maximum: int) -> Receive | None:
    lengths = Headers(scope=scope).getlist("content-length")
    if lengths:
        value = lengths[0]
        if len(lengths) != 1 or not value.isascii() or not value.isdecimal():
            raise Failure(400)
        if len(value) > 20 or int(value) > maximum:
            raise Failure(413)
    body = bytearray()
    while True:
        message = await receive()
        if message["type"] == "http.disconnect":
            return None
        chunk = message.get("body", b"")
        if len(body) + len(chunk) > maximum:
            raise Failure(413)
        body.extend(chunk)
        if not message.get("more_body"):
            break
    if lengths and len(body) != int(value):
        raise Failure(400)
    sent = False

    async def replay():
        nonlocal sent
        if sent:
            return await receive()
        sent = True
        return {"type": "http.request", "body": bytes(body), "more_body": False}

    return replay


class RequestBoundary:
    def __init__(self, app: ASGIApp, *, telemetry, limit: int):
        self.app = app
        self.telemetry = telemetry
        self.limit = limit

    async def __call__(self, scope: Scope, receive: Receive, send: Send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        operation = ROUTES.get((scope["method"], scope["path"]), "unknown")
        if scope["method"] == "GET" and _ASSESSMENT_PATH.fullmatch(scope["path"]):
            operation = "read_assessment"
        elif scope["method"] == "GET" and _TRACE_PATH.fullmatch(scope["path"]):
            operation = "read_trace"
        trace = self.telemetry.start(operation)
        state = scope.setdefault("state", {})
        state.update(trace=trace, trace_id=trace.trace_id)
        status, started = 500, False

        async def emit(message):
            nonlocal started, status
            if message["type"] == "http.response.start":
                started, status = True, message["status"]
                headers = MutableHeaders(scope=message)
                headers["X-Trace-Id"] = str(trace.trace_id)
                headers["Cache-Control"] = "no-store"
                headers["X-Content-Type-Options"] = "nosniff"
                headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
            await send(message)

        try:
            stream = await bounded(scope, receive, self.limit)
            if stream is None:
                status, state["reason"] = 400, "INVALID_REQUEST"
                return
            await self.app(scope, stream, emit)
        except Exception as exc:
            # Never pass request bodies, exceptions, DSNs or HTTP details to access logs.
            failure = exc if isinstance(exc, Failure) else Failure(
                503 if isinstance(exc, SQLAlchemyError) else 500
            )
            state["reason"] = failure.code
            if not started:
                await failure.response(trace.trace_id)(scope, receive, emit)
            else:
                status = 500
        finally:
            await run_in_threadpool(trace.finish, status, reason_code=state.get("reason"),
                                    persist=operation != "health")
