"""Allocate the trace and enforce a body bound before FastAPI parses anything."""
import re

from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import Headers, MutableHeaders
from starlette.exceptions import HTTPException
from starlette.types import ASGIApp, Receive, Scope, Send

from phisinglenai.observability import audit
from phisinglenai.observability.operations import operation_for
from phisinglenai.observability.service import request_environment

from .errors import Failure, MESSAGES

BASE = "/api/v1/phishing"
TRACE_BASE = "/api/v1/admin/monitoring/traces"
_TRACE_PATH = re.compile(TRACE_BASE + "/[^/]+")
_SOURCE_PATH = re.compile("/api/v1/admin/sources/[^/]+")
_JOB_STOP = re.compile("/api/v1/admin/collection/jobs/[^/]+/stop")
ROUTES = {
    ("GET", BASE + "/mira/chat"): "mira_chat",
    ("GET", "/api/v1/context/cards"): "read_cards",
    ("POST", "/api/v1/context/decision"): "decide_card",
    ("GET", "/api/v1/admin/collection/jobs"): "read_jobs",
    ("POST", "/api/v1/admin/collection/jobs"): "queue_job",
    ("GET", BASE + "/releases/current"): "current_knowledge",
    ("GET", "/api/v1/admin/sources"): "read_sources",
    ("POST", "/api/v1/admin/sources"): "register_source",
    ("POST", "/api/v1/admin/knowledge/drafts"): "draft_knowledge",
    ("GET", "/api/v1/admin/knowledge/releases"): "read_knowledge",
    ("POST", "/api/v1/admin/knowledge/review"): "review_knowledge",
    ("POST", "/api/v1/admin/knowledge/publish"): "publish_knowledge",
    ("POST", "/api/v1/admin/knowledge/revoke"): "revoke_knowledge",
    ("GET", "/api/v1/admin/models"): "read_models",
    ("POST", "/api/v1/admin/models/promote"): "promote_model",
    ("POST", "/api/v1/admin/rollback"): "rollback",
    ("POST", BASE + "/verify/start"): "verify_start",
    ("POST", BASE + "/verify/answer"): "verify_answer",
    ("GET", BASE + "/assessments"): "history",
    ("DELETE", BASE + "/assessments"): "delete_history",
    ("POST", BASE + "/feedback"): "feedback",
    ("GET", BASE + "/preferences"): "read_preferences",
    ("PATCH", BASE + "/preferences"): "patch_preferences",
    ("GET", BASE + "/health"): "health",
    ("GET", BASE + "/ready"): "ready",
    ("POST", BASE + "/analyze"): "analyze",
    ("POST", BASE + "/analyze/batch"): "analyze_batch",
}
_DELETION_PATH = re.compile(BASE + "/deletions/[^/]+")
_VERIFY_PATH = re.compile(BASE + "/verify/sessions/[^/]+")
_CONTEXT_PATH = re.compile(BASE + "/assessments/[^/]+/sessions/[^/]+/context(/proposals|/confirm)?")
_CONTEXT_OPERATIONS = {
    ("GET", None): "context_read", ("DELETE", None): "context_delete",
    ("POST", "/proposals"): "context_propose", ("POST", "/confirm"): "context_confirm",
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
        elif scope["method"] == "DELETE" and _ASSESSMENT_PATH.fullmatch(scope["path"]):
            operation = "delete_assessment"
        elif scope["method"] == "GET" and _DELETION_PATH.fullmatch(scope["path"]):
            operation = "deletion_progress"
        elif scope["method"] == "GET" and _TRACE_PATH.fullmatch(scope["path"]):
            operation = "read_trace"
        elif scope["method"] == "POST" and _JOB_STOP.fullmatch(scope["path"]):
            operation = "stop_job"
        elif scope["method"] == "PATCH" and _SOURCE_PATH.fullmatch(scope["path"]):
            operation = "change_source"
        elif scope["method"] == "DELETE" and _VERIFY_PATH.fullmatch(scope["path"]):
            operation = "verify_delete"
        elif match := _CONTEXT_PATH.fullmatch(scope["path"]):
            operation = _CONTEXT_OPERATIONS.get((scope["method"], match[1]), "unknown")
        private = scope["path"].startswith(("/api/v1/admin/", "/api/v1/context/"))
        if private and operation == "unknown":
            operation = operation_for(scope["method"], scope["path"])
        trace = self.telemetry.start(operation)
        env_token = request_environment.set(self.telemetry.env)
        state = scope.setdefault("state", {})
        state.update(trace=trace, trace_id=trace.trace_id)
        status, started = 500, False

        async def emit(message):
            nonlocal started, status
            if message["type"] == "http.response.start":
                started, status = True, message["status"]
                if private and status >= 400 and "app" in scope and scope["app"].state.database:
                    await run_in_threadpool(audit.failed, scope, operation, status)
                headers = MutableHeaders(scope=message)
                headers["X-Trace-Id"] = str(trace.trace_id)
                headers["Cache-Control"] = "no-store"
                headers["X-Content-Type-Options"] = "nosniff"
                headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
            await send(message)

        try:
            if operation != "health":
                await run_in_threadpool(trace.persist_receipt)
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
            request_environment.reset(env_token)
            await run_in_threadpool(trace.finish, status, reason_code=state.get("reason"),
                                    persist=operation != "health")
