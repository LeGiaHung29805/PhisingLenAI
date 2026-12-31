"""Closed-schema HTTP telemetry. Only server-issued IDs and categorical values enter logs."""
from contextvars import ContextVar
from datetime import UTC, datetime
import json
import re
import sys
from threading import Lock
from time import monotonic_ns
from uuid import UUID, uuid4

from sqlalchemy import Connection, Engine, text

from .metrics import Metrics, OPERATIONS


request_environment: ContextVar[str | None] = ContextVar("request_environment", default=None)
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
    "revision_checked": {"REVISION_CONFLICT","SESSION_CLOSED"},
    "session_closed": {"OK"},
    "question_selected": {"V2", "V3"},
    "fact_confirmed": {"OK"},
    "fact_replaced": {"OK"},
    "citation_checked": {"OK", "STALE"},
    "advice_invalidated": {"STALE"},
    "context_resumed": {"OK"},
    "context_proposed": {"OK", "UNTRACKED"},
    "context_saved": {"OK"},
    "context_deleted": {"OK"},
    "context_replaced": {"OK"},
    "context_withdrawn": {"OK"},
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
_EVENT_SQL = """
    INSERT INTO app.trace_event (
        schema_version, env, event_id, trace_id, root_trace_id, attempt_id, seq, assessment_id,
        span_id, parent_span_id, stage, status, reason_code, duration_ms, occurred_at, data_redacted
    ) VALUES (
        1, :env, :event_id, :trace_id, :root_trace_id, :attempt_id, :seq, :assessment_id,
        :span_id, :parent_span_id, :stage, :status, :reason_code, :duration_ms, :occurred_at,
        CAST(:data_redacted AS jsonb)
    )
"""
# Only re-deliverable telemetry tolerates duplicate event IDs. The P1 commit
# marker is mandatory in the business transaction and must fail on conflict.
_INSERT = text(_EVENT_SQL + " ON CONFLICT (event_id) DO NOTHING")
# Keep the receipt, terminal and required P1 commit separate. Batch only the
# redacted spans from one attempt, preserving the same column allowlist.
_BATCH = text("""
    INSERT INTO app.trace_event (
        schema_version, env, event_id, trace_id, root_trace_id, attempt_id, seq, assessment_id,
        span_id, parent_span_id, stage, status, reason_code, duration_ms, occurred_at, data_redacted
    )
    SELECT 1, env, event_id, trace_id, root_trace_id, attempt_id, seq, NULL,
           span_id, parent_span_id, stage, status, reason_code, duration_ms, occurred_at, data_redacted
    FROM jsonb_to_recordset(CAST(:batch AS jsonb)) AS r(
        env text, event_id uuid, trace_id uuid, root_trace_id uuid, attempt_id uuid, seq int,
        span_id text, parent_span_id text, stage text, status text, reason_code text, duration_ms int,
        occurred_at timestamptz, data_redacted jsonb
    ) ORDER BY seq ON CONFLICT (event_id) DO NOTHING
""")
_COMMIT_MARKER = text(_EVENT_SQL)
_SELECT = text("""
    SELECT schema_version, env, event_id, trace_id, root_trace_id, attempt_id, seq,
           span_id, parent_span_id, stage, status, reason_code, duration_ms,
           occurred_at, ingested_at, data_redacted
      FROM app.trace_event
     WHERE trace_id = :trace_id AND env = :env AND schema_version = 1
       AND occurred_at >= statement_timestamp() - interval '30 days'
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
        k: v.astimezone(UTC).isoformat(timespec="microseconds").replace("+00:00", "Z")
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

    def audit_failed(self, trace_id: UUID) -> None:
        self.metrics.audit_failed()
        self._log({"trace_id": trace_id, "env": self.env, "reason_code": "AUDIT_WRITE_FAILED"})

    def _admit(self, event: dict) -> None:
        """An independent commit gives a denominator even if all event writes fail."""
        if self._engine is None:
            return
        try:
            with self._engine.begin() as conn:
                conn.exec_driver_sql("SELECT set_config('lock_timeout','100ms',true),"
                                     " set_config('statement_timeout','300ms',true)")
                conn.execute(text("""
                    INSERT INTO app.ops_ingress(attempt_id,env,operation,received_at)
                    VALUES (:attempt,:env,:operation,:at) ON CONFLICT DO NOTHING
                """),dict(attempt=event["attempt_id"],env=self.env,at=event["occurred_at"],
                             operation=event["data_redacted"]["operation"]))
        except Exception:
            self.metrics.ingress_failed()
            self._log({"trace_id":event["trace_id"],"env":self.env,"reason_code":"INGRESS_WRITE_FAILED"})

    def _save(self, events: list[dict], *, receipt: bool = False, decision=None) -> bool:
        if self._engine is None:
            return False
        try:
            # No dependency on the request transaction. A rolled-back request
            # can still be diagnosed. Business commit markers belong in that
            # transaction itself and are deliberately not emitted here.
            with self._engine.begin() as connection:
                connection.exec_driver_sql("SELECT set_config('lock_timeout','100ms',true),"
                                           " set_config('statement_timeout','500ms',true)")
                if len(events) == 1:
                    event = events[0]
                    connection.execute(_INSERT, {**event, "assessment_id": None,
                                                 "data_redacted": json.dumps(event["data_redacted"])})
                elif events:
                    connection.execute(_BATCH, {"batch": json.dumps(events, default=str)})
                if decision:
                    # Keep the terminal even if concurrent erasure wins the race.
                    try:
                        with connection.begin_nested():
                            connection.execute(text("""
                                INSERT INTO app.trace_reference
                                  (attempt_id,session_id,revision,epoch,turn_count,question_id,state,advice_mode,citations)
                                SELECT :attempt,s.id,:revision,:epoch,:turn_count,:question,:state,:mode,CAST(:citations AS text[])
                                  FROM app.verification_session s JOIN app.assessment a ON s.assessment_id=a.id
                                 WHERE s.id=:session AND a.trace_id=:root
                                   AND s.state<>'EXPIRED' AND s.expires_at>clock_timestamp()
                                 FOR SHARE OF s
                                ON CONFLICT (attempt_id) DO NOTHING
                            """), decision)
                            # A context confirmation returns only a revision. Only a
                            # later response with advice can satisfy this receipt.
                            if decision["mode"] is not None and decision["revision"] > 0:
                                connection.execute(text("""
                                    INSERT INTO app.ops_context_reply(attempt_id,event_id)
                                    SELECT r.attempt_id,e.event_id FROM app.trace_reference r
                                      JOIN app.context_event e ON e.session_id=r.session_id
                                           AND e.revision=r.revision
                                      JOIN app.verification_session s ON s.id=r.session_id
                                           AND s.revision=r.revision
                                     WHERE r.attempt_id=:attempt
                                       AND s.state IN ('COMPLETED','EARLY_STOPPED')
                                    ON CONFLICT DO NOTHING
                                """), {"attempt": decision["attempt"]})
                    except Exception:
                        self.metrics.trace_failed()
            return True
        except Exception:
            # A failed early receipt is retried with the terminal batch. Count loss once.
            if receipt:
                return False
            self.metrics.trace_failed()
            self._log({"trace_id": events[0]["trace_id"], "env": self.env,
                       "reason_code": "TRACE_WRITE_FAILED"})
            return False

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
        self._decision = None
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

    def stage(self, name: str, status_code: int = 200, *, duration_ms: int | None = None) -> None:
        if (type(name) is not str or name not in _STAGES or type(status_code) is not int
                or (duration_ms is not None and (type(duration_ms) is not int or duration_ms<0))
                or not 100 <= status_code <= 599):
            raise ValueError("Invalid assessment stage")
        with self._lock:
            status = "ERROR" if status_code >= 500 else "DENIED" if status_code >= 400 else "OK"
            self._event(name, status, _reason(status_code, None), {}, duration_ms)

    def agent(self, stage: str, reason: str, duration_ms: int = 0) -> None:
        if (stage not in _AGENT or reason not in _AGENT[stage] or type(duration_ms) is not int
                or duration_ms < 0):
            raise ValueError("Invalid agent event")
        with self._lock:
            status = "ERROR" if reason in {"ERROR", "LOOKUP_ERROR", "TIMEOUT"} else "OK"
            if stage == "revision_checked":
                status = "DENIED"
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
            conn.execute(_COMMIT_MARKER, {
                **event, "root_trace_id": self.trace_id, "assessment_id": assessment_id,
                "data_redacted": json.dumps(event["data_redacted"]),
            })

    def decision(self, *, session_id, revision, epoch, turn_count, question, state, mode, citations):
        """Only typed identifiers, never question text, answers, advice, P2 or HTML."""
        from .projection import safe_refs, safe_version

        if (mode not in (None,"TEMPLATE","GENERAL","EXPLAIN") or
                state not in {"EXPIRED","ACTIVE","EARLY_STOPPED","COMPLETED"}):
            return
        with self._lock:
            self._decision = {
                "attempt":self.attempt_id, "root":self.root_trace_id, "session":session_id,
                "revision":revision, "epoch":epoch, "question":safe_version(question),
                "turn_count": turn_count,
                "state":state, "mode":mode, "citations":safe_refs(citations),
            }

    def delivery(self, assessment_id: UUID):
        """Store independent evidence of a returned response, including discarded late replies."""
        def observe(late: bool, validated: bool, elapsed_ms: int) -> None:
            try:
                with self._telemetry._engine.begin() as conn:
                    conn.exec_driver_sql("SET LOCAL statement_timeout='500ms'")
                    conn.execute(text("""
                        INSERT INTO app.ops_delivery(assessment_id,trace_id,env,late,validated,elapsed_ms)
                        SELECT assessment_id,:trace,:env,:late,:valid,:ms FROM app.llm_reservation
                         WHERE assessment_id=:id AND sent_count=1
                        ON CONFLICT (assessment_id) DO NOTHING
                    """), {"id": assessment_id, "trace": self.trace_id, "env": self._telemetry.env,
                           "late": late, "valid": validated, "ms": elapsed_ms})
            except Exception:
                self._telemetry.metrics.trace_failed()
                self._telemetry._log({"trace_id": self.trace_id, "env": self._telemetry.env,
                                      "reason_code": "DELIVERY_EVIDENCE_FAILED"})
        return observe

    def persist_receipt(self) -> None:
        """Keep evidence of a request even when its handler never reaches finish()."""
        with self._lock:
            if len(self._events) == 1 and self._events[0]["stage"] == "request_received":
                self._telemetry._admit(self._events[0])
                if self._telemetry._save(self._events, receipt=True):
                    self._events.clear()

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
            self._telemetry._save(self._events,decision=self._decision if status_code<400 else None)
