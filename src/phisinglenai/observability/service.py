"""Closed-schema HTTP telemetry. Only server-issued IDs and categorical values enter logs."""
from datetime import UTC, datetime
import json
import re
import sys
from threading import Lock
from time import monotonic_ns
from uuid import UUID, uuid4

from sqlalchemy import Connection, Engine, text

from .metrics import Metrics, OPERATIONS


_ENVS = {"test", "demo", "replay", "staging", "production", "local"}
_CLAIMS = {"PENDING", "COMPLETE", "CONFLICT", "REPLAY", "DELETED", "FAILED", "CLAIMED"}
_REASONS = {
    400: "INVALID_REQUEST", 401: "UNAUTHORIZED", 403: "FORBIDDEN", 404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED", 409: "CONFLICT", 410: "DELETED", 413: "TOO_LARGE",
    422: "INVALID_REQUEST", 429: "RATE_LIMITED", 503: "UNAVAILABLE",
}
_ALTERNATIVES = {409: "REQUEST_IN_PROGRESS", 503: "NOT_READY"}
_SPAN_ID = re.compile("[0-9a-f]{16}")
_STAGES = {"snapshot_checked", "bundle_selected", "inference_finished", "evidence_checked", "route_decided"}
_ITEM_FIELDS = {"operation", "batch_trace_id", "item_index"}
_AGENT = {
    "session_opened": {"V2", "V3"},
    "session_closed": {"OK"},
    "question_selected": {"V2", "V3"},
    "fact_confirmed": {"OK"},
    "fact_replaced": {"OK"},
    "citation_checked": {"OK", "STALE"},
    "advice_invalidated": {"STALE"},
    "context_resumed": {"OK"},
    "context_saved": {"OK"},
    "context_deleted": {"OK"},
    "kb_lookup": {"OFF", "MATCH", "MISS", "HINT", "REVOKED", "ERROR"},
    "llm_reserved": {"RESERVED"},
    "dispatch_committed": {"SENT"},
    "llm_sent": {"ACKNOWLEDGED"},
    "llm_finished": {"SUCCESS", "TIMEOUT", "ERROR", "CANCELLED", "STALE"},
    "advice_emitted": {"GENERAL", "TEMPLATE", "EXPLAIN"},
    "fallback": {"INSUFFICIENT", "STOPPED", "NO_PACKAGE", "STALE", "LOCAL_ONLY", "PENDING",
                 "NO_TEMPLATE", "TIMEOUT", "ERROR", "CANCELLED", "LOOKUP_ERROR", "SOURCE_UNAVAILABLE",
                 "EXPIRED", "UNAVAILABLE"},
}
_REDACTED_FIELDS = {
    **{name: {"operation"} for name in _AGENT},
    **{name: {"operation"} for name in _STAGES},
    "assessment_committed": {"operation"},
    "request_received": {"operation"},
    "access_checked": {"operation", "allowed"},
    "idempotency_checked": {"operation", "claim"},
    "request_finished": {"operation", "http_status"},
}
_EVIDENCE_REASONS = {"OK", "NO_VERIFIED_EVIDENCE", "ADDITIVITY_FAILED", "XAI_TIMEOUT", "XAI_UNAVAILABLE"}
_VALID_REASONS = {*_EVIDENCE_REASONS, "ACCESS_DENIED", "INTERNAL_ERROR", *_REASONS.values(),
                  *_ALTERNATIVES.values(), *_CLAIMS}
_INSERT = text("""
    INSERT INTO app.trace_event (
        schema_version, env, event_id, trace_id, root_trace_id, attempt_id, seq, assessment_id,
        span_id, parent_span_id, stage, status, reason_code, duration_ms, occurred_at, data_redacted
    ) VALUES (
        1, :env, :event_id, :trace_id, :root_trace_id, :attempt_id, :seq, :assessment_id,
        :span_id, :parent_span_id, :stage, :status, :reason_code, :duration_ms, :occurred_at,
        CAST(:data_redacted AS jsonb)
    )
""")
_SELECT = text("""
    SELECT schema_version, env, event_id, trace_id, root_trace_id, attempt_id, seq,
           span_id, parent_span_id, stage, status, reason_code, duration_ms,
           occurred_at, ingested_at, data_redacted
      FROM app.trace_event
     WHERE trace_id = :trace_id AND env = :env AND schema_version = 1
     ORDER BY attempt_id, seq LIMIT 100
""")
_STDOUT_LOCK = Lock()


def _reason(code: int, supplied: str | None) -> str:
    if supplied is not None and _ALTERNATIVES.get(code) == supplied:
        return _ALTERNATIVES[code]
    if code < 400:
        return "OK"
    return _REASONS.get(code, "INTERNAL_ERROR" if code >= 500 else "INVALID_REQUEST")


def _public(row: dict) -> dict:
    return {
        k: v.astimezone(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")
        if isinstance(v, datetime) else str(v) if isinstance(v, UUID) else v
        for k, v in row.items()
    }


def _validate(row: dict) -> None:
    # Recheck the allowlist on read. Legacy writers could use arbitrary JSONB.
    data = row["data_redacted"]
    if type(data) is not dict:
        raise ValueError("Invalid trace fields")
    fields = _REDACTED_FIELDS.get(row["stage"])
    if row["stage"] == "request_received" and data.get("operation") == "analyze_item":
        fields = _ITEM_FIELDS
        batch = data.get("batch_trace_id")
        index = data.get("item_index")
        if type(batch) is not str or type(index) is not int or not 0 <= index < 100:
            raise ValueError("Invalid batch fields")
        batch_id = UUID(batch)
        if not batch_id.int or str(batch_id) != batch:
            raise ValueError("Invalid batch UUID")
    if (
        data.keys() != fields
        or type(data["operation"]) is not str or data["operation"] not in OPERATIONS
        or ("allowed" in data and type(data["allowed"]) is not bool)
        or ("claim" in data and (type(data["claim"]) is not str or data["claim"] not in _CLAIMS))
        or ("http_status" in data and (type(data["http_status"]) is not int
                                      or not 100 <= data["http_status"] <= 599))
        or row["reason_code"] not in _AGENT.get(row["stage"], _VALID_REASONS)
        or row["status"] not in {"STARTED", "OK", "DENIED", "ERROR"}
        or not _SPAN_ID.fullmatch(row["span_id"] or "")
        or (row["parent_span_id"] is not None and not _SPAN_ID.fullmatch(row["parent_span_id"]))
    ):
        raise ValueError("Invalid trace fields")


class Telemetry:
    """One instance per app. Perform the synchronous finish/lookup outside the event loop."""

    def __init__(self, engine: Engine | None = None, env: str = "test") -> None:
        if env not in _ENVS:
            raise ValueError("Unknown telemetry environment")
        self.env = env
        self._engine = engine
        self.metrics = Metrics()

    def start(self, operation: str) -> "RequestTrace":
        return RequestTrace(self, operation)

    def start_item(self, batch_trace_id: UUID, index: int) -> "RequestTrace":
        if not isinstance(batch_trace_id, UUID) or not batch_trace_id.int:
            raise ValueError("Expected batch UUID")
        return RequestTrace(self, "analyze_item", batch_trace_id=batch_trace_id, item_index=index)

    def _log(self, fields: dict) -> None:
        # Emit one JSON line even when called inside an exception handler. Never
        # stringify the exception, HTTP object, SQL, headers, raw URL or payload.
        try:
            line = json.dumps(_public(fields), separators=(",", ":"))
            with _STDOUT_LOCK:
                sys.stdout.write(line + "\n")
        except Exception:
            self.metrics.log_failed()

    def _save(self, events: list[dict]) -> None:
        if self._engine is None:
            return
        try:
            # No dependency on the request transaction. A rolled-back request
            # can still be diagnosed. Business commit markers belong in that
            # transaction itself and are deliberately not emitted here.
            with self._engine.begin() as connection:
                connection.exec_driver_sql("SET LOCAL lock_timeout = '100ms'")
                connection.exec_driver_sql("SET LOCAL statement_timeout = '500ms'")
                connection.execute(_INSERT, [
                    {**event, "assessment_id": None, "data_redacted": json.dumps(event["data_redacted"])}
                    for event in events
                ])
        except Exception:
            self.metrics.trace_failed()
            self._log({"trace_id": events[0]["trace_id"], "env": self.env,
                       "reason_code": "TRACE_WRITE_FAILED"})

    def lookup(self, trace_id: UUID) -> list[dict]:
        """Internal read only. Callers must authorize and audit any disclosure."""
        if not isinstance(trace_id, UUID) or not trace_id.int:
            raise ValueError("Expected trace UUID")
        if self._engine is None:
            raise RuntimeError("Trace storage disabled")
        with self._engine.connect() as connection:
            rows = connection.execute(_SELECT, {"trace_id": trace_id, "env": self.env})
            result = []
            for row in rows.mappings():
                event = dict(row)
                _validate(event)
                result.append(_public(event))
            return result


class RequestTrace:
    """Lifecycle of one HTTP attempt. No generic kwargs, tags or arbitrary messages."""

    def __init__(self, telemetry: Telemetry, operation: str, *, batch_trace_id: UUID | None = None,
                 item_index: int | None = None) -> None:
        self._telemetry = telemetry
        self._operation = operation if type(operation) is str and operation in OPERATIONS else "unknown"
        self._start = monotonic_ns()
        self._span = uuid4().hex[:16]
        self.trace_id = uuid4()
        self.attempt_id = uuid4()
        self.root_trace_id: UUID | None = None
        self._lock = Lock()
        self._finished = False
        self._events: list[dict] = []
        self._seq = 0
        fields = {} if batch_trace_id is None else {
            "batch_trace_id": str(batch_trace_id), "item_index": item_index,
        }
        self._event("request_received", "STARTED", "OK", fields)

    def _new_event(self, stage: str, status: str, reason: str, fields: dict,
                   duration_ms: int | None = None) -> dict:
        if self._finished:
            raise RuntimeError("Trace already finished")
        self._seq += 1
        child = stage not in {"request_received", "request_finished"}
        event = {
            "schema_version": 1, "env": self._telemetry.env, "occurred_at": datetime.now(UTC),
            "event_id": uuid4(), "trace_id": self.trace_id, "root_trace_id": self.root_trace_id,
            "attempt_id": self.attempt_id, "seq": self._seq,
            "span_id": uuid4().hex[:16] if child else self._span,
            "parent_span_id": self._span if child else None,
            "stage": stage, "status": status, "reason_code": reason, "duration_ms": duration_ms,
            "data_redacted": {"operation": self._operation, **fields},
        }
        _validate(event)
        return event

    def _event(self, stage: str, status: str, reason: str, fields: dict,
               duration_ms: int | None = None) -> None:
        event = self._new_event(stage, status, reason, fields, duration_ms)
        self._events.append(event)
        self._telemetry._log(event)

    def stage(self, name: str, status_code: int = 200) -> None:
        if (type(name) is not str or name not in _STAGES or type(status_code) is not int
                or not 100 <= status_code <= 599):
            raise ValueError("Invalid assessment stage")
        with self._lock:
            status = "ERROR" if status_code >= 500 else "DENIED" if status_code >= 400 else "OK"
            self._event(name, status, _reason(status_code, None), {})

    def agent(self, stage: str, reason: str, duration_ms: int = 0) -> None:
        if (stage not in _AGENT or reason not in _AGENT[stage] or type(duration_ms) is not int
                or duration_ms < 0):
            raise ValueError("Invalid agent event")
        with self._lock:
            status = "ERROR" if reason in {"ERROR", "LOOKUP_ERROR", "TIMEOUT"} else "OK"
            self._event(stage, status, reason, {}, duration_ms)

    def evidence(self, duration_ms: int, reason: str) -> None:
        """Log only a bounded vocabulary and elapsed time, never the observation or score."""
        if (type(duration_ms) is not int or duration_ms < 0
                or type(reason) is not str or reason not in _EVIDENCE_REASONS):
            raise ValueError("Invalid evidence trace")
        status = "OK" if reason in ("OK", "NO_VERIFIED_EVIDENCE") else "ERROR"
        with self._lock:
            self._event("evidence_checked", status, reason, {}, duration_ms)

    def committed(self, conn: Connection, assessment_id: UUID) -> None:
        """Write only in the assessment transaction. A rollback leaves a seq gap, never a log."""
        if not isinstance(assessment_id, UUID) or not assessment_id.int:
            raise ValueError("Expected assessment UUID")
        with self._lock:
            event = self._new_event("assessment_committed", "OK", "OK", {})
            conn.execute(_INSERT, {
                **event, "root_trace_id": self.trace_id, "assessment_id": assessment_id,
                "data_redacted": json.dumps(event["data_redacted"]),
            })

    def link_root(self, root_trace_id: UUID) -> None:
        """Link only after the caller has checked resource ownership."""
        if not isinstance(root_trace_id, UUID) or not root_trace_id.int:
            raise ValueError("Expected root UUID")
        with self._lock:
            if self._finished or self.root_trace_id not in (None, root_trace_id):
                raise RuntimeError("Cannot replace trace root")
            self.root_trace_id = root_trace_id

    def access(self, allowed: bool) -> None:
        if not isinstance(allowed, bool):
            raise ValueError("Invalid access decision")
        with self._lock:
            self._event("access_checked", "OK" if allowed else "DENIED",
                        "OK" if allowed else "ACCESS_DENIED", {"allowed": allowed})

    def idempotency(self, claim: str) -> None:
        if type(claim) is not str or claim not in _CLAIMS:
            raise ValueError("Unknown claim state")
        with self._lock:
            status = {"FAILED": "ERROR", "CONFLICT": "DENIED", "DELETED": "DENIED"}.get(claim, "OK")
            self._event("idempotency_checked", status, claim, {"claim": claim})

    def finish(self, status_code: int, *, reason_code: str | None = None, persist: bool = True) -> None:
        """Emit one terminal and one latency sample, including on early errors."""
        if not isinstance(status_code, int) or not 100 <= status_code <= 599:
            raise ValueError("Invalid HTTP status")
        status_code = int(status_code)
        with self._lock:
            if self._finished:
                return
            ms = (monotonic_ns() - self._start) // 1_000_000
            status = "ERROR" if status_code >= 500 else "DENIED" if status_code >= 400 else "OK"
            self._event("request_finished", status, _reason(status_code, reason_code),
                        {"http_status": status_code}, ms)
            self._finished = True
        self._telemetry.metrics.observe(self._operation, status_code, ms)
        if persist:
            self._telemetry._save(self._events)
