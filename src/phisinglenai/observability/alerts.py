"""Versioned alert policy. All percentages are fractions. Lack of data cannot clear an incident."""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from math import isfinite

from sqlalchemy import text

from .rollups import ratio

POLICY = "ops-1"
# One open incident per (environment, rule, version). Re-notify at most once per 15 min.
LATENCY_MS = {"B1": 150, "B3": 500, "B4": 800}
CRITICAL = {
    "ACCESS_BREACH",
    "P1_CHANGED",
    "EVIDENCE_MISMATCH",
    "REVOKED_SOURCE_USED",
    "DUPLICATE_DISPATCH",
    "PRIVACY_BREACH",
    "MISSING_AUDIT",
    "INVALID_TELEMETRY",
}


@dataclass(frozen=True)
class Signal:
    rule: str
    severity: str
    owner: str
    observed: float | None
    sample: int
    firing: bool | None
    version: str = POLICY

    @property
    def status(self) -> str:
        if self.firing is None:
            return "INSUFFICIENT"
        return "FIRING" if self.firing else "NORMAL"


def evaluate(five, previous, fifteen, ops, baseline, *, critical=(), spend=None, budget=None):
    result = []

    def emit(rule, severity, owner, observed, sample, condition, minimum=0):
        valid = observed is not None and isfinite(observed) and sample >= minimum
        result.append(Signal(rule, severity, owner, observed, sample, condition if valid else None))

    for code in sorted(CRITICAL):
        n = sum(c == code for c in critical)
        emit(code, "P0", "RELEASER", n, n, n > 0)
    rate = five["rate_5xx"]
    emit("HTTP_5XX", "P1", "SUPPORT", rate, five["completed"], (rate or 0) > 0.01, 100)
    for name, target in LATENCY_MS.items():
        curr, prev = (next(m for m in w["modes"] if m["mode"] == name) for w in (five, previous))
        n = min(curr["n"], prev["n"])
        emit(
            "P95_" + name,
            "P1" if name != "B4" else "P2",
            "ML_ENGINEER",
            curr["p95_ms"],
            n,
            (curr["p95_ms"] or 0) > target and (prev["p95_ms"] or 0) > target,
            100,
        )
    delta = None
    if five["degraded_rate"] is not None and baseline["degraded_rate"] is not None:
        delta = five["degraded_rate"] - baseline["degraded_rate"]
    emit(
        "DEGRADED_INCREASE",
        "P2",
        "ML_ENGINEER",
        delta,
        min(five["full_requests"], baseline["full_requests"]),
        delta is not None and round(delta, 10) >= 0.10,
        1,
    )
    emit(
        "LLM_TIMEOUT",
        "P1",
        "SUPPORT",
        ops["timeout_rate"],
        ops["sent"],
        (ops["timeout_rate"] or 0) > 0.05,
        50,
    )
    emit(
        "LOOKUP_ERROR",
        "P1",
        "SUPPORT",
        ops["lookup_error_rate"],
        ops["enabled_lookups"],
        (ops["lookup_error_rate"] or 0) > 0.02,
        50,
    )
    delivery = fifteen["ingress"]
    emit(
        "TRACE_GAPS",
        "P2",
        "SUPPORT",
        delivery["coverage"],
        delivery["expected"],
        delivery["coverage"] is not None and delivery["coverage"] < 0.99,
        100,
    )
    queue = fifteen["queue"]
    emit(
        "OUTBOX_AGE",
        "P2",
        "SUPPORT",
        queue["oldest_s"] or 0,
        queue["outbox_pending"] + queue["object_purges"],
        (queue["oldest_s"] or 0) > 300,
    )
    emit(
        "PURGE_EXHAUSTED",
        "P2",
        "SUPPORT",
        queue["failed_purge"],
        queue["exhausted"],
        queue["failed_purge"] > 0,
    )
    emit("COLLECTOR_STALE", "P2", "SUPPORT", fifteen["collector_age_s"] or 0, 1, fifteen["stale"])
    unknown = ratio(ops["sent"] - ops["billed"], ops["sent"])
    emit("COST_UNKNOWN", "P2", "AUDITOR", unknown, ops["sent"], (unknown or 0) > 0.05, 50)
    fraction = ratio(spend, budget) if spend is not None and budget else None
    emit("DAILY_BUDGET", "P2", "AUDITOR", fraction, ops["sent"], (fraction or 0) >= 0.80)
    return result


def bucket(now: datetime, minutes=5):
    seconds = int(now.timestamp())
    return datetime.fromtimestamp(seconds - seconds % (minutes * 60), tz=UTC)


def persist(conn, env, now, signal: Signal):
    """Run under the per-env worker advisory lock. A retry cannot manufacture healthy windows."""
    params = {
        "env": env,
        "rule": signal.rule,
        "version": signal.version,
        "now": now,
        "owner": signal.owner,
        "severity": signal.severity,
        "observed": signal.observed,
        "sample": signal.sample,
        "bucket": now,
    }
    row = (
        conn.execute(
            text("""
        SELECT * FROM app.ops_incident WHERE env=:env AND rule=:rule AND version=:version
         AND state<>'RESOLVED' FOR UPDATE
    """),
            params,
        )
        .mappings()
        .first()
    )
    if not row:
        if signal.firing:
            return conn.scalar(
                text("""
                INSERT INTO app.ops_incident(env,rule,version,severity,owner_role,first_seen,last_seen,
                                             checked_at,last_bucket,observed,sample)
                VALUES (:env,:rule,:version,:severity,:owner,:now,:now,:now,:bucket,:observed,:sample)
                RETURNING id
            """),
                params,
            )
        return None
    if row["checked_at"] >= now:
        return row["id"]
    params["id"] = row["id"]
    if signal.firing:
        recur = row["state"] == "MITIGATED"
        params.update(notify=now - row["last_bucket"] >= timedelta(minutes=15), recur=recur)
        conn.execute(
            text("""
            UPDATE app.ops_incident SET last_seen=:now,checked_at=:now,healthy_windows=0,healthy_since=NULL,
                observed=:observed,sample=:sample,occurrences=occurrences+CAST(:notify AS integer),
                last_bucket=CASE WHEN :notify THEN :now ELSE last_bucket END,
                state=CASE WHEN :recur THEN 'OPEN' ELSE state END,revision=revision+CAST(:recur AS integer),
                acknowledged_by=CASE WHEN :recur THEN NULL ELSE acknowledged_by END,
                mitigated_by=CASE WHEN :recur THEN NULL ELSE mitigated_by END,
                evidence_id=CASE WHEN :recur THEN NULL ELSE evidence_id END WHERE id=:id
        """),
            params,
        )
        if recur:
            conn.execute(
                text("""
                INSERT INTO app.ops_transition(incident_id,revision,state,reason,changed_at,trace_id)
                SELECT id,revision,'OPEN','RECURRENCE',:now,gen_random_uuid() FROM app.ops_incident WHERE id=:id
            """),
                params,
            )
    else:
        # A switch of clock bucket (or a repeated sample) proves nothing. Measure
        # disjoint intervals after mitigation. A missing sample restarts probation.
        healthy = row["healthy_windows"]
        since = row["healthy_since"]
        duration = timedelta(
            minutes=15
            if signal.rule in {"TRACE_GAPS", "LLM_TIMEOUT", "LOOKUP_ERROR", "COST_UNKNOWN"}
            else 5
        )
        if signal.firing is None or row["state"] != "MITIGATED":
            since, healthy = None, 0
        elif since is None or now - row["checked_at"] > timedelta(minutes=6):
            since, healthy = now, 0
        elif now - since >= duration:
            since, healthy = now, min(2, healthy + 1)
        conn.execute(
            text("""
            UPDATE app.ops_incident SET healthy_windows=:healthy,healthy_since=:since,checked_at=:now WHERE id=:id
        """),
            params | {"healthy": healthy, "since": since},
        )
    return row["id"]
