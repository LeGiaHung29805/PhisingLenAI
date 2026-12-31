"""M11 dashboard, trace explorer and AgentOps read models. All windows are half-open UTC."""

from datetime import timedelta

from sqlalchemy import text

from .projection import INTERNAL, MAX_ATTEMPTS, safe_version, scan
from .reconcile import dispatch, ledger
from .rollups import counts, ratio, traffic


def freshness(conn, env, now):
    last = conn.execute(
        text("""
        SELECT completed_at,config_version,partial,invalid_events
          FROM app.ops_heartbeat WHERE env=:env
    """),
        {"env": env},
    ).first()
    age = (now - last.completed_at).total_seconds() if last else None
    return {
        "as_of": now,
        "env": env,
        "last_collection": last.completed_at if last else None,
        "collector_age_s": max(0, int(age)) if age is not None else None,
        "collector_partial": last.partial if last else None,
        "stale": age is None or age > 300 or age < -5,
    }


def cohort(conn, start, end, filters=None, *, sessions=False):
    """Use the creation clock for budget, and the opening clock for session outcomes."""
    filters = filters or {}
    column = "s.opened_at" if sessions else "a.created_at"
    rows = conn.execute(
        text(f"""
        SELECT a.id,a.trace_id,a.created_at,a.mode,a.route,a.bundle_id,a.release_id,
               m.invite_verify,m.status,m.selector,s.id IS NOT NULL AS started,
               s.state,s.stop_reason,s.turn_count,s.opened_at,s.id AS session_id
          FROM app.assessment a JOIN app.assessment_manifest m ON m.assessment_id=a.id
          LEFT JOIN app.verification_session s ON s.assessment_id=a.id
          LEFT JOIN app.llm_reservation l ON l.assessment_id=a.id
         WHERE {column}>=:start AND {column}<:end
           AND (CAST(:mode AS text) IS NULL OR a.mode=:mode)
           AND (CAST(:status AS text) IS NULL OR m.status=:status)
           AND (CAST(:version AS text) IS NULL OR :version IN (
                a.bundle_id,a.release_id,a.policy_version,m.versions->>'questions',
                m.versions->>'schema',m.versions->>'extractor',m.versions->>'calibration',
                m.versions->>'taxonomy'))
           AND (CAST(:variant AS text) IS NULL OR m.selector=:variant)
           AND (CAST(:release AS text) IS NULL OR a.release_id=:release)
           AND (CAST(:model AS text) IS NULL OR l.model_version=:model)
           AND (CAST(:prompt AS text) IS NULL OR l.prompt_version=:prompt)
         ORDER BY {column} DESC,a.id DESC LIMIT 10001
    """),
        dict(
            start=start,
            end=end,
            **{
                k: filters.get(k)
                for k in ("mode", "status", "version", "variant", "release", "model", "prompt")
            },
        ),
    ).mappings()
    return [dict(row) for row in rows]


def effective_facts(conn, opened):
    if not opened:
        return 0, 0
    return conn.execute(
        text("""
        SELECT sum(c.confirmed)::bigint,sum(c.unknown)::bigint
          FROM unnest(CAST(:keys AS uuid[])) ids(session_id)
          CROSS JOIN LATERAL app.ops_session_counts(ids.session_id) c
    """),
        {"keys": [r["session_id"] for r in opened]},
    ).one()


def backlog(conn, now):
    queue = conn.execute(
        text("""
        SELECT count(*) AS pending,min(coalesce(enqueued_at,available_at)) AS oldest,
               count(*) FILTER (WHERE attempts>=5) AS exhausted,
               count(*) FILTER (WHERE attempts>=5 AND kind='PURGE') AS failed_purge
          FROM app.context_outbox WHERE delivered_at IS NULL
    """)
    ).one()
    purges = conn.execute(text("SELECT count(queued_at),min(queued_at) FROM app.object_purge")).one()
    lease = conn.scalar(
        text("""
        SELECT count(*) FROM app.idempotency WHERE status='PENDING' AND lease_until<:now
    """),
        {"now": now},
    )
    oldest = min((t for t in (queue.oldest, purges[1]) if t is not None), default=None)
    return {
        "outbox_pending": queue.pending,
        "oldest_s": max(0, int((now - oldest).total_seconds())) if oldest else None,
        "exhausted": queue.exhausted,
        "failed_purge": queue.failed_purge,
        "object_purges": purges[0],
        "expired_leases": lease,
    }


def grounding(conn, assessed):
    """D3. Validate links and snapshot hashes without reading HTML, excerpts, scores or feature names."""
    data = (
        conn.execute(
            text("""
        SELECT assessment_id,input_kind,ranked,unavailable,total,grounded,dangling,predicted,abstained
          FROM app.ops_grounding WHERE assessment_id=ANY(CAST(:keys AS uuid[]))
    """),
            {"keys": [r["id"] for r in assessed]},
        ).all()
        if assessed
        else []
    )
    full = {x.assessment_id for x in data if x.input_kind in ("HTML", "SNAPSHOT_REF")}
    degraded = sum(r["status"] == "DEGRADED" and r["id"] in full for r in assessed)
    total = sum(r.total for r in data)
    grounded = sum(r.grounded for r in data)
    labels = sum(r.predicted for r in data)
    abstained = sum(r.abstained for r in data)
    return {
        "full_requests": len(full),
        "degraded": degraded,
        "degraded_rate": ratio(degraded, len(full)),
        "url_only": sum(x.input_kind == "URL" for x in data),
        "ranked": sum(x.ranked for x in data),
        "xai_unavailable": sum(x.unavailable for x in data),
        "signals": total,
        "grounded": grounded,
        "grounding_rate": ratio(grounded, total),
        "invalid_links": sum(r.dangling for r in data),
        "predicted": labels,
        "abstained": abstained,
        "abstention_rate": ratio(abstained, labels),
    }


def ingress(conn, env, start, end, now, projection):
    complete = [a.entry["attempt_id"] for a in projection.attempts if a.product and a.entry["complete"]]
    row = conn.execute(
        text("""
        WITH accepted AS MATERIALIZED (
            SELECT attempt_id FROM app.ops_ingress
            WHERE env=:env AND received_at>=:start AND received_at<:end
              AND NOT (operation=ANY(:internal)) AND left(operation,6)<>'admin_'
        ), timing AS (
            -- Look up each receipt by its indexed attempt ID. Without the lateral
            -- boundary a fresh database can repeatedly scan the entire environment
            -- before PostgreSQL has collected statistics for the new trace rows.
            SELECT extract(epoch FROM e.ingested_at-e.occurred_at)*1000 AS ms
            FROM accepted a CROSS JOIN LATERAL (
                SELECT ingested_at,occurred_at FROM app.trace_event
                 WHERE env=:env AND attempt_id=a.attempt_id AND schema_version=1
                   AND ingested_at<=:now OFFSET 0
            ) e
        )
        SELECT (SELECT count(*) FROM accepted) AS expected,
               (SELECT count(*) FROM accepted WHERE attempt_id=ANY(CAST(:ids AS uuid[]))) AS present,
               count(*) AS events,count(*) FILTER(WHERE ms>300000) AS late,
               count(*) FILTER(WHERE ms < -5000) AS clock_skew,
               percentile_disc(.95) WITHIN GROUP(ORDER BY ms) AS p95 FROM timing
    """),
        dict(env=env, start=start, end=end, now=now, internal=sorted(INTERNAL), ids=complete),
    ).one()
    return {
        "expected": row.expected,
        "complete": row.present,
        "unregistered": len(complete) - row.present,
        "coverage": ratio(row.present, row.expected),
        "events": row.events,
        "late": row.late,
        "clock_skew": row.clock_skew,
        "p95_ingest_ms": max(0, round(row.p95)) if row.p95 is not None else None,
    }


def health(conn, env, start, end, now, filters=None):
    projection = scan(conn, env, start, end, filters, as_of=now)
    summary = traffic(projection, start, end)
    assessed = cohort(conn, start, end, filters)
    evidence = grounding(conn, assessed)
    registered = (
        None if filters and any(filters.values()) else ingress(conn, env, start, end, now, projection)
    )
    gaps = bool(
        registered and (registered["expected"] != registered["complete"] or registered["unregistered"])
    )
    info = freshness(conn, env, now)
    return {
        **info,
        **summary,
        "start": start,
        "end": end,
        "partial": bool(
            gaps or summary["partial"] or info["collector_partial"] or len(assessed) > MAX_ATTEMPTS
        ),
        "ingress": registered,
        "assessments": len(assessed),
        **evidence,
        "routes": counts(r["route"] for r in assessed),
        "bundles": counts(safe_version(r["bundle_id"]) for r in assessed),
        "releases": counts(safe_version(r["release_id"]) for r in assessed),
        "queue": backlog(conn, now),
    }


def _context_metrics(conn, attempts, decisions, now):
    """Proposal outcomes follow issue time. Writes use their own request time."""
    proposals = [
        a.entry["attempt_id"]
        for a in attempts
        if a.entry["operation"] == "context_propose"
        and a.entry["http_status"] == 201
        and a.entry["claim"] != "REPLAY"
    ]
    states = (
        list(
            conn.scalars(
                text("""
            SELECT CASE WHEN closed_at<=:now THEN disposition
                        WHEN expires_at<=:now THEN 'EXPIRED' ELSE 'PENDING' END
              FROM app.ops_proposal_lifecycle
             WHERE attempt_id=ANY(CAST(:ids AS uuid[]))
        """),
                {"now": now, "ids": proposals},
            )
        )
        if proposals
        else []
    )
    confirmed = states.count("CONFIRMED")
    pending = states.count("PENDING")
    expired = states.count("EXPIRED")
    closed = states.count("INVALIDATED")
    # Proposals are previews. The write denominator includes admitted commands
    # to save an answer (or skip), commit a confirmation, or erase a session.
    writes = [
        a.entry["http_status"]
        for a in attempts
        if a.entry["operation"]
        in {"verify_answer", "context_confirm", "context_delete", "verify_delete"}
        and a.entry["claim"] != "REPLAY"
        and a.entry["http_status"] not in (None, 401, 403, 429)
    ]
    failed = sum(status >= 500 for status in writes)
    edits = sum(bool(a.values("fact_replaced") or a.values("context_replaced")) for a in decisions)
    withdrawals = sum(bool(a.values("context_withdrawn")) for a in decisions)
    committed = (
        edits
        + withdrawals
        + sum(
            bool(
                a.values("fact_confirmed")
                or (a.entry["operation"] == "context_confirm" and a.values("context_saved"))
            )
            for a in decisions
        )
    )
    return {
        "proposed": len(proposals),
        "accepted": confirmed,
        "pending": pending,
        "expired": expired,
        "invalidated": closed,
        "missing": len(proposals) - len(states),
        "acceptance": ratio(confirmed, confirmed + pending),
        "expiry_rate": ratio(expired, len(states)),
        "writes": len(writes),
        "write_failures": failed,
        "write_rejected": sum(400 <= status < 500 for status in writes),
        "failure_rate": ratio(failed, len(writes)),
        "committed": committed,
        "edit_rate": ratio(edits, committed),
        "withdrawal_rate": ratio(withdrawals, committed),
    }


def agentops(conn, env, start, end, now, filters=None):
    people = cohort(conn, start, end, filters)
    subset = {r["id"] for r in people} if filters and any(filters.values()) else None
    reservations = ledger(conn, env, start, end, cohort=subset)
    info = freshness(conn, env, now)
    trace_filters = dict(filters or {})
    trace_filters["assessment_status"] = trace_filters.pop("status", None)
    projection = scan(conn, env, start, end, trace_filters, as_of=now)
    attempts = [a for a in projection.attempts if a.product and a.entry["received"]]
    # A receipt-only CONFIRM may first deliver advice on a later GET or resume.
    # The durable claim is unique across workers, pagination, retries and windows.
    candidates = [a.entry["attempt_id"] for a in attempts if a.values("advice_emitted")]
    first_replies = (
        set(
            conn.scalars(
                text("""
            SELECT attempt_id::text FROM app.ops_context_reply
             WHERE attempt_id=ANY(CAST(:ids AS uuid[]))
        """),
                {"ids": candidates},
            )
        )
        if candidates
        else set()
    )
    decisions = [
        a
        for a in attempts
        if a.entry["http_status"] in (200, 204)
        and (
            a.entry["attempt_id"] in first_replies
            or (
                a.entry["operation"]
                in {
                    "verify_start",
                    "verify_answer",
                    "context_confirm",
                    "context_delete",
                    "verify_delete",
                }
                and a.entry["claim"] != "REPLAY"
                and not a.values("context_resumed")
            )
        )
    ]
    context = _context_metrics(conn, attempts, decisions, now)
    lookups = [v for a in decisions for v in a.values("kb_lookup")]
    enabled = [v for v in lookups if v != "OFF"]
    responses = [v for a in decisions for v in a.values("advice_emitted")]
    fallbacks = [v for a in decisions for v in a.values("fallback")]
    invited = [r for r in people if r["invite_verify"] and r["route"] == "VERIFY"]
    started = sum(r["started"] for r in invited)
    open_sessions = cohort(conn, start, end, filters, sessions=True)
    confirmed, unknown = effective_facts(conn, open_sessions)
    undated = sum(r["started"] and not r["opened_at"] for r in people)
    skipped = sum(r["stop_reason"] == "SKIPPED" for r in open_sessions)
    # A later return belongs to the cohort in which this session was opened.
    resumed_count = (
        conn.scalar(
            text("""
        SELECT count(DISTINCT t.root_trace_id) FROM app.trace_event t
         WHERE t.root_trace_id=ANY(CAST(:roots AS uuid[]))
           AND t.env=:env AND t.schema_version=1 AND t.stage='context_resumed' AND t.status='OK'
           AND t.data_redacted='{"operation":"verify_start"}'::jsonb
           AND t.occurred_at>=:start AND t.occurred_at<:now AND t.ingested_at<=:now
           AND EXISTS(SELECT FROM app.trace_event z WHERE z.env=:env AND z.attempt_id=t.attempt_id
                       AND z.stage='request_finished' AND z.status='OK' AND z.ingested_at<=:now)
           AND NOT EXISTS(SELECT FROM app.trace_event z WHERE z.env=:env AND z.attempt_id=t.attempt_id
                           AND z.stage='idempotency_checked' AND z.reason_code='REPLAY')
    """),
            dict(env=env, start=start, now=now, roots=[r["trace_id"] for r in open_sessions]),
        )
        if open_sessions
        else 0
    )
    current = sum(r["state"] == "ACTIVE" for r in open_sessions)
    return {
        **info,
        **dispatch(reservations, len(people)),
        "start": start,
        "end": end,
        "partial": bool(
            info["collector_partial"]
            or projection.invalid
            or projection.truncated
            or context["missing"]
            or undated
            or max(len(people), len(reservations), len(open_sessions)) > MAX_ATTEMPTS
            or any(not a.entry["complete"] for a in attempts)
        ),
        "context": context,
        "provisional": end > now - timedelta(hours=24) or bool(current) or bool(context["pending"]),
        "invited": len(invited),
        "accepted": started,
        "acceptance": ratio(started, len(invited)),
        "opening_unknown": undated,
        "opened": len(open_sessions),
        "still_open": current,
        "skipped": skipped,
        "skip_rate": ratio(skipped, len(open_sessions)),
        "resumed": resumed_count,
        "resume_rate": ratio(resumed_count, len(open_sessions)),
        "selectors": counts(r["selector"] for r in open_sessions),
        "confirmed": confirmed,
        "answers_unknown": unknown,
        "unknown_rate": ratio(unknown, confirmed),
        "turns": sum(r["turn_count"] for r in open_sessions),
        "edits": sum(
            len(a.values("fact_replaced")) + len(a.values("context_replaced")) for a in decisions
        ),
        "withdrawals": sum(len(a.values("context_withdrawn")) for a in decisions),
        "deleted_sessions": sum(len(a.values("context_deleted")) for a in decisions),
        "lookup": counts(lookups),
        "enabled_lookups": len(enabled),
        "lookup_errors": enabled.count("ERROR"),
        "lookup_error_rate": ratio(enabled.count("ERROR"), len(enabled)),
        "match_rate": ratio(enabled.count("MATCH"), len(enabled)),
        "rag_recall_at_5": None,
        "advice": counts(responses),
        "template_rate": ratio(responses.count("TEMPLATE"), len(responses)),
        "fallbacks": counts(fallbacks),
        "general_rate": ratio(responses.count("GENERAL"), len(responses)),
        "fallback_without_dispatch": sum(
            bool(a.values("fallback")) and not a.values("dispatch_committed") for a in decisions
        ),
        "fallback_after_dispatch": sum(
            bool(a.values("dispatch_committed") and a.values("fallback")) for a in decisions
        ),
        "citations": counts(v for a in decisions for v in a.values("citation_checked")),
        "rereads": sum(
            bool(a.values("advice_emitted")) and a.entry["attempt_id"] not in first_replies
            for a in attempts
            if a.entry["operation"] == "read_assessment"
            or a.entry["claim"] == "REPLAY"
            or a.values("context_resumed")
        ),
        "low_volume": len(enabled) < 50 or len(reservations) < 50,
    }


def traces(conn, env, start, end, filters, root, now):
    projection = scan(conn, env, start, end, filters, root, as_of=now)
    return {
        **freshness(conn, env, now),
        "items": [a.entry for a in projection.attempts],
        "partial": bool(projection.invalid or projection.truncated),
        "invalid": projection.invalid,
        "start": start,
        "end": end,
    }
