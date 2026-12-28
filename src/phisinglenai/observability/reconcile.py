"""Count provider delivery only when there is independent evidence of a response."""

from sqlalchemy import text

from .projection import safe_version
from .rollups import counts, latency, ratio


def ledger(conn, env, start, end, *, cohort=None):
    """By assessment creation for intact P1s. Retain a separate unlinked spend count after erasure."""
    rows = conn.execute(
        text("""
        SELECT l.assessment_id,l.status,l.sent_count,l.tokens,l.cost,l.model_version,l.prompt_version,
               d.received_at,d.late,d.validated,d.elapsed_ms,a.id IS NULL AS orphan,
               EXISTS (SELECT FROM app.trace_event e WHERE e.env=:env AND e.schema_version=1
                       AND e.root_trace_id=a.trace_id AND e.stage='llm_sent'
                       AND e.reason_code='ACKNOWLEDGED' AND e.status='OK'
                       AND e.data_redacted='{"operation":"verify_answer"}'::jsonb) AS ack
          FROM app.llm_reservation l
          LEFT JOIN app.assessment a ON a.id=l.assessment_id
          LEFT JOIN app.ops_delivery d ON d.assessment_id=l.assessment_id AND d.env=:env
         WHERE ((a.created_at>=:start AND a.created_at<:end)
            OR (a.id IS NULL AND l.reserved_at>=:start AND l.reserved_at<:end))
            AND (CAST(:ids AS uuid[]) IS NULL OR a.id=ANY(CAST(:ids AS uuid[])))
         ORDER BY l.reserved_at DESC,l.assessment_id DESC LIMIT 10001
    """),
        {"env": env, "start": start, "end": end, "ids": list(cohort) if cohort is not None else None},
    ).mappings()
    return [dict(r) for r in rows]


def evidence(row):
    if not row["sent_count"]:
        return "NOT_COMMITTED"
    if row["late"]:
        return "LATE_DISCARDED"
    if row["validated"] or row["ack"] or row["status"] == "SUCCESS":
        return "ACKNOWLEDGED"
    if row["received_at"]:
        return "RESPONSE_REJECTED"
    return "UNKNOWN"


def dispatch(rows, n):
    committed = [r for r in rows if r["sent_count"]]
    sent = [r for r in committed if evidence(r) != "UNKNOWN"]
    timeout = [r for r in committed if r["status"] == "TIMEOUT"]
    timed_out = sum(r["status"] == "TIMEOUT" for r in sent)
    billed = [r for r in sent if r["cost"] is not None]
    token_rows = [r for r in sent if r["tokens"] is not None]
    linked = [r for r in committed if not r["orphan"]]
    confirmed = sum(not r["orphan"] for r in sent)
    # Legacy M9 does not carry a currency. Keep unknown units separate per model.
    models = {safe_version(r["model_version"]) for r in billed}
    return {
        "n": n,
        "reserved": len(rows),
        "committed": len(committed),
        "sent": len(sent),
        "unknown": len(committed) - len(sent),
        "timeout": len(timeout),
        "timeout_confirmed": timed_out,
        "timeout_rate": ratio(timed_out, len(sent)),
        "late_discarded": sum(bool(r["late"]) for r in sent),
        "success": sum(r["status"] == "SUCCESS" for r in rows),
        "cancelled": sum(r["status"] == "CANCELLED" for r in rows),
        "orphan_reservations": sum(r["orphan"] for r in rows),
        "zero": max(0, n - len(linked)),
        "one": confirmed,
        "unconfirmed": len(linked) - confirmed,
        "cap": 1,
        "tokens": sum(r["tokens"] for r in token_rows) if token_rows else None,
        "cost": float(sum(r["cost"] for r in billed))
        if billed and len(models) == 1 and None not in models
        else None,
        "currency": None,
        "billed": len(billed),
        "coverage": ratio(len(billed), len(sent)),
        "token_coverage": ratio(len(token_rows), len(sent)),
        "delivery_coverage": ratio(len(sent), len(committed)),
        "providers": counts(safe_version(r["model_version"]) for r in rows),
        "prompts": counts(safe_version(r["prompt_version"]) for r in rows),
        "delivery": counts(evidence(r) for r in rows),
        "provider_latency": latency(r["elapsed_ms"] for r in sent),
    }
