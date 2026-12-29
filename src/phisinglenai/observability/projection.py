"""Project the closed trace protocol. No arbitrary JSON, HTTP inputs or P1 cross this boundary."""

import re
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import text

from .service import _validate

VERSION_FIELDS = (
    "bundle",
    "schema",
    "extractor",
    "calibration",
    "kb",
    "questions",
    "taxonomy",
    "policy",
)
SAFE_VERSION = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.+-]{0,79}")
MAX_ATTEMPTS = 10_000
MAX_EVENTS = 100_000
ANALYSIS = {"analyze", "analyze_item"}
INTERNAL = {
    "ready",
    "health",
    "read_trace",
    "register_source",
    "read_sources",
    "read_cards", "decide_card", "read_jobs", "queue_job", "stop_job",
    "change_source",
    "draft_knowledge",
    "read_knowledge",
    "review_knowledge",
    "publish_knowledge",
    "revoke_knowledge",
    "read_models",
    "promote_model",
    "rollback_model",
    "rollback",
}


def safe_version(value) -> str | None:
    if isinstance(value, str) and SAFE_VERSION.fullmatch(value):
        return value
    return None


# Same identifier grammar as the reviewed M8 package. A dotted KB version
# remains a reference, while a URL or a free-text fragment never does.
_KB_ID = r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}"
_REFERENCE = re.compile(rf"E[0-9]{{2,6}}|(?:ITEM|CARD):{_KB_ID}:{_KB_ID}")


def safe_refs(refs):
    if not isinstance(refs, list):
        return []
    return [v for v in refs[:16] if isinstance(v, str) and _REFERENCE.fullmatch(v)]


def versions(pins) -> dict:
    if not isinstance(pins, dict):
        return {}
    return {k: checked for k in VERSION_FIELDS if (checked := safe_version(pins.get(k)))}


def instant(value) -> datetime:
    return value if isinstance(value, datetime) else datetime.fromisoformat(value)


@dataclass
class Attempt:
    entry: dict
    events: list[dict]
    committed_at: datetime | None

    def matches(self, filters: dict, metadata=None) -> bool:
        entry = self.entry
        for key, value in filters.items():
            if value is None:
                continue
            if key == "stage":
                ok = any(e["stage"] == value for e in self.events)
            elif key == "reason":
                ok = any(e["reason"] == value for e in self.events)
            elif key == "min_ms":
                ok = entry["duration_ms"] is not None and entry["duration_ms"] >= value
            elif key in {"variant", "release", "model", "prompt", "assessment_status"}:
                ok = (metadata or {}).get(key) == value
            elif key == "missing_assessment":
                ok = bool(not metadata) == value
            elif key == "version":
                ok = value in entry["versions"].values()
            elif key == "trace_id":
                ok = str(value) == str(entry["trace_id"])
            else:
                ok = entry[key] == value
            if not ok:
                return False
        return True

    @property
    def product(self):
        key = self.entry["operation"]
        return key not in INTERNAL and not key.startswith("admin_")

    def values(self, stage):
        return [event["reason"] for event in self.events if event["stage"] == stage]


def project(rows: list[dict], meta=None) -> Attempt:
    """A gap, an orphan or a malformed parent is PARTIAL, never a synthesized timeout."""
    unique = {}
    for row in rows:
        _validate(row)
        if not row["event_id"] or not row["attempt_id"] or not row["seq"]:
            raise ValueError("Invalid event identity")
        previous = unique.setdefault(row["event_id"], row)
        if previous != row:
            raise ValueError("Conflicting event")
    ordered = sorted(unique.values(), key=lambda e: e["seq"])
    first, last = ordered[0], ordered[-1]
    operation = first["data_redacted"]["operation"]
    received = first["stage"] == "request_received"
    terminal = last["stage"] == "request_finished"
    roots = {str(r["root_trace_id"]) for r in ordered if r["root_trace_id"]}
    if len(roots) > 1:
        raise ValueError("Conflicting root")
    trace_id = str(first["trace_id"])
    root = next(iter(roots), trace_id)
    start = instant(first["occurred_at"])
    complete = received and terminal and last["duration_ms"] is not None
    events, failed, committed_at, lookup, claim = [], None, None, None, None
    spans = set()
    for seq, row in enumerate(ordered, 1):
        stage, reason = row["stage"], row["reason_code"]
        if (
            row["attempt_id"] != first["attempt_id"]
            or row["trace_id"] != first["trace_id"]
            or row["env"] != first["env"]
            or row["data_redacted"]["operation"] != operation
        ):
            raise ValueError("Mixed attempt")
        boundary = stage in ("request_received", "request_finished")
        valid_span = (
            row["parent_span_id"] is None and row["span_id"] == first["span_id"]
            if boundary
            else row["parent_span_id"] == first["span_id"] and row["span_id"] not in spans
        )
        if (
            row["seq"] != seq
            or not valid_span
            or (stage == "request_received" and seq != 1)
            or (stage == "request_finished" and seq != len(ordered))
        ):
            complete = False
        spans.add(row["span_id"])
        when = instant(row["occurred_at"])
        if stage == "assessment_committed":
            committed_at = when
        if stage == "kb_lookup":
            lookup = reason
        if stage == "idempotency_checked":
            claim = reason
        if (
            row["status"] in ("ERROR", "DENIED") or reason in {"REVOKED", "STALE", "SOURCE_UNAVAILABLE"}
        ) and not failed:
            failed = row
        events.append(
            {
                "seq": seq if complete else row["seq"],
                "event_id": str(row["event_id"]),
                "stage": stage,
                "status": row["status"],
                "reason": reason,
                "span_id": row["span_id"],
                "parent_span_id": row["parent_span_id"],
                "at": when,
                "elapsed_ms": max(0, round((when - start).total_seconds() * 1000)) if received else None,
                "duration_ms": row["duration_ms"],
            }
        )
    http = last["data_redacted"].get("http_status") if terminal else None
    focus = failed or last
    meta = meta or {}
    pins = versions(meta.get("versions"))
    before = bool(
        operation in ANALYSIS
        and http
        and http >= 400
        and not committed_at
        and not meta
        and claim not in {"REPLAY", "COMPLETE", "DELETED"}
    )
    lookup_reason = next((e["reason"] for e in reversed(events) if e["stage"] == "fallback"), None)
    return Attempt(
        {
            "trace_id": trace_id,
            "root_trace_id": root,
            "attempt_id": str(first["attempt_id"]),
            "occurred_at": start,
            "operation": operation,
            "stage": focus["stage"],
            "reason_code": focus["reason_code"],
            "duration_ms": last["duration_ms"] if terminal else None,
            "status": (
                "PARTIAL"
                if not complete
                else "ERROR"
                if http >= 500
                else "DENIED"
                if http >= 400
                else "DEGRADED"
                if meta.get("status") == "DEGRADED"
                else "OK"
            ),
            "http_status": http,
            "complete": complete,
            "received": received,
            "before_p1": before,
            "commit": bool(committed_at),
            "claim": claim,
            "lookup": lookup,
            "mode": meta.get("mode"),
            "route": meta.get("route"),
            "versions": pins,
            "fallback": lookup_reason,
            "guard": any(
                e["reason"] in ("ACCESS_DENIED", "STALE", "REVOKED", "SOURCE_UNAVAILABLE")
                for e in events
            ),
            "batch_trace_id": first["data_redacted"].get("batch_trace_id"),
            "item_index": first["data_redacted"].get("item_index"),
        },
        events,
        committed_at,
    )


def metadata(conn, roots):
    if not roots:
        return {}
    rows = conn.execute(
        text("""
        SELECT a.trace_id,a.mode,a.route,m.status,m.versions,m.status AS assessment_status,
               m.selector AS variant,a.release_id AS release,l.model_version AS model,l.prompt_version AS prompt
          FROM app.assessment a LEFT JOIN app.assessment_manifest m ON m.assessment_id=a.id
          LEFT JOIN app.llm_reservation l ON l.assessment_id=a.id
         WHERE a.trace_id=ANY(CAST(:roots AS uuid[]))
    """),
        {"roots": list(roots)},
    ).mappings()
    return {str(row["trace_id"]): dict(row) for row in rows}


@dataclass
class Projection:
    attempts: list[Attempt]
    invalid: int = 0
    truncated: bool = False


def scan(conn, env, start, end, filters=None, root=None, *, as_of=None) -> Projection:
    """Window by receipt time. Include orphaned events; never move a late terminal into another cohort."""
    filters = filters or {}
    # Select candidates by indexed event time, then fetch all their spans even when the
    # terminal crossed the requested end. No client data is interpolated into SQL.
    rows = conn.execute(
        text("""
        WITH keys AS MATERIALIZED (
          SELECT attempt_id,min(occurred_at) AS first_at
            FROM app.trace_event
           WHERE env=:env AND schema_version=1 AND occurred_at>=:start AND occurred_at<:end
             AND (CAST(:target AS uuid) IS NULL OR trace_id=:target)
             AND (CAST(:root AS uuid) IS NULL OR trace_id=:root OR root_trace_id=:root)
           GROUP BY attempt_id ORDER BY first_at DESC,attempt_id DESC LIMIT :max_keys
        )
        SELECT e.event_id,e.trace_id,e.attempt_id,e.seq,e.env,e.root_trace_id,e.span_id,
               e.parent_span_id,e.status,e.reason_code,e.duration_ms,e.stage,e.occurred_at,
               e.data_redacted
          FROM keys k JOIN app.trace_event e ON k.attempt_id=e.attempt_id AND e.env=:env
         WHERE e.schema_version=1
           AND e.occurred_at>=statement_timestamp()-interval '30 days'
           AND e.ingested_at<=coalesce(:cutoff,statement_timestamp())
         ORDER BY k.first_at DESC,e.attempt_id DESC,e.seq LIMIT :max_events
    """),
        dict(
            env=env,
            start=start,
            end=end,
            root=root,
            target=filters.get("trace_id"),
            max_keys=MAX_ATTEMPTS + 1,
            max_events=MAX_EVENTS + 1,
            cutoff=as_of,
        ),
    ).mappings()
    groups, roots = defaultdict(list), set()
    for row in rows:
        groups[row["attempt_id"]].append(dict(row))
        roots.add(row["root_trace_id"] or row["trace_id"])
    metadata_by_root = metadata(conn, roots)
    out = Projection(
        [], truncated=len(groups) > MAX_ATTEMPTS or sum(map(len, groups.values())) > MAX_EVENTS
    )
    for index, events in enumerate(groups.values()):
        if index >= MAX_ATTEMPTS:
            break
        link = next((r["root_trace_id"] for r in events if r["root_trace_id"]), events[0]["trace_id"])
        if root and str(link) != str(root):
            continue
        try:
            attempt = project(events, metadata_by_root.get(str(link)))
        except (ValueError, KeyError, TypeError, IndexError, AttributeError):
            out.invalid += 1
            continue
        if start <= attempt.entry["occurred_at"] < end and attempt.matches(
            filters, metadata_by_root.get(str(link))
        ):
            out.attempts.append(attempt)
    out.attempts.sort(key=lambda a: (a.entry["occurred_at"], a.entry["trace_id"]), reverse=True)
    return out
