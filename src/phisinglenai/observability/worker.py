"""Run monitored collection or a separate read-only heartbeat check. No work is scheduled from a request or server startup."""

import argparse
import json
import os
import time
from dataclasses import replace
from datetime import UTC, timedelta
from math import isfinite

from sqlalchemy import text

from phisinglenai.persistence import Database

from .alerts import POLICY, evaluate, persist
from .operations import ADMIN
from .projection import safe_version
from .queries import agentops, freshness, health
from .service import _ENVS

# Rate windows need time for terminals to arrive. Critical detections, spend,
# backlog and heartbeat still use the live collection clock.
WINDOW_LAG = timedelta(seconds=30)


def _critical(conn, env, start, end):
    # An authenticated denial is a correct enforcement, not evidence of unauthorized disclosure.
    codes = list(
        conn.scalars(
            text("""
        SELECT DISTINCT v.rule FROM app.ops_violation v
         WHERE v.env=:env AND v.detected_at>=:start AND v.detected_at<:end
           AND NOT EXISTS (SELECT FROM app.ops_incident i WHERE i.env=v.env AND i.rule=v.rule
                                AND i.last_seen>=v.detected_at)
    """),
            dict(env=env, start=start, end=end),
        )
    )
    if conn.scalar(
        text("""
        SELECT 1 FROM app.trace_event t
         WHERE t.env=:env AND t.ingested_at>=:start AND t.ingested_at<:end
           -- The previous schema did not associate every audit record with
           -- its environment. Do not flag a legacy receipt as a new omission.
           AND t.ingested_at>=(SELECT activated_at FROM app.audit_namespace)
           AND t.stage='request_finished' AND t.schema_version=1
           AND t.data_redacted->>'operation'=ANY(:ops)
           AND NOT EXISTS (SELECT FROM app.audit_projection a WHERE a.trace_id=t.trace_id AND a.env=t.env)
         LIMIT 1
    """),
        dict(
            env=env,
            start=start,
            end=end,
            ops=[
                *ADMIN.values(),
                "read_trace",
                "read_sources",
                "read_cards", "decide_card", "read_jobs", "queue_job", "stop_job",
                "register_source",
                "change_source",
                "draft_knowledge",
                "read_knowledge",
                "review_knowledge",
                "publish_knowledge",
                "revoke_knowledge",
                "read_models",
                "promote_model",
                "rollback",
            ],
        ),
    ):
        codes.append("MISSING_AUDIT")
    if conn.scalar(
        text("""
        SELECT 1 FROM app.trace_event t
         WHERE t.env=:env AND t.ingested_at>=:start AND t.ingested_at<:end
           AND t.stage='dispatch_committed' AND t.root_trace_id IS NOT NULL AND t.schema_version=1
           AND EXISTS (SELECT FROM app.trace_event other
                        WHERE other.env=t.env AND other.root_trace_id=t.root_trace_id
                          AND other.stage='dispatch_committed' AND other.schema_version=1
                          AND other.ingested_at<:end AND other.attempt_id<>t.attempt_id)
         LIMIT 1
    """),
        dict(env=env, start=start, end=end),
    ):
        codes.append("DUPLICATE_DISPATCH")
    return codes


def collect(conn, env, *, now=None, daily_budget=None, priced_model=None):
    """Single transaction. If the worker fails the previous heartbeat ages into STALE."""
    if env not in _ENVS:
        raise ValueError("Invalid environment")
    conn.exec_driver_sql("SET LOCAL statement_timeout='20s'")
    conn.exec_driver_sql("SET LOCAL lock_timeout='2s'")
    conn.execute(text("SELECT pg_advisory_xact_lock(hashtextextended(:env,11025))"), {"env": env})
    now = (now or conn.scalar(text("SELECT clock_timestamp()"))).astimezone(UTC)
    last = conn.scalar(text("SELECT completed_at FROM app.ops_heartbeat WHERE env=:env"), {"env": env})
    if last and last >= now:
        return []
    minute = timedelta(minutes=1)
    week = timedelta(days=7)
    end = now - WINDOW_LAG
    five = health(conn, env, end - 5 * minute, end, now)
    previous = health(conn, env, end - 10 * minute, end - 5 * minute, now)
    fifteen = health(conn, env, end - 15 * minute, end, now)
    baseline = health(conn, env, end - week - 5 * minute, end - week, now)
    ops = agentops(conn, env, end - 15 * minute, end, now)
    codes = _critical(conn, env, last or now - 15 * minute, now)
    if fifteen["invalid_links"]:
        codes.append("EVIDENCE_MISMATCH")
    if fifteen["invalid"]:
        codes.append("INVALID_TELEMETRY")
    spend = None
    if priced_model and daily_budget:
        spend = conn.scalar(
            text("""
            SELECT sum(cost)::float FROM app.llm_reservation
             WHERE sent_count=1 AND model_version=:model AND sent_at>=:start AND sent_at<:now
        """),
            dict(
                model=priced_model, start=now.replace(hour=0, minute=0, second=0, microsecond=0), now=now
            ),
        )
    if not last:
        fifteen["stale"] = False  # This is the first completed collection.
    signals = evaluate(
        five, previous, fifteen, ops, baseline, critical=codes, spend=spend, budget=daily_budget
    )
    partial = any(w["truncated"] for w in (five, previous, fifteen, baseline)) or bool(
        fifteen["invalid"]
    )
    receipt = fifteen["ingress"]
    # Recompute from this cycle. Inheriting the previous collector_partial
    # would keep a recovered collector permanently partial.
    incomplete = bool(
        receipt["unregistered"]
        or receipt["expected"] != receipt["complete"]
        or ops["context"]["missing"]
    )
    for i, signal in enumerate(signals):
        # An observed critical violation always fires. A blind spot cannot
        # establish recovery, even if the surviving subset looks healthy.
        if (
            partial
            and signal.severity != "P0"
            and signal.rule not in {"COLLECTOR_STALE", "OUTBOX_AGE", "PURGE_EXHAUSTED"}
        ) or ((partial or incomplete) and signal.firing is False):
            signal = signals[i] = replace(signal, firing=None)
        persist(conn, env, now, signal)
        conn.execute(
            text("""
            INSERT INTO app.ops_signal(env,rule,version,severity,status,observed,sample,assessed_at)
            VALUES (:env,:rule,:version,:severity,:status,:observed,:sample,:now)
            ON CONFLICT (env,rule,version) DO UPDATE SET status=excluded.status,
                observed=excluded.observed,sample=excluded.sample,assessed_at=excluded.assessed_at
        """),
            dict(
                env=env,
                rule=signal.rule,
                version=signal.version,
                severity=signal.severity,
                status=signal.status,
                observed=signal.observed,
                sample=signal.sample,
                now=now,
            ),
        )
    conn.execute(text("DELETE FROM app.ops_snapshot WHERE expires_at<=:now"), {"now": now})
    conn.execute(text("DELETE FROM app.ops_export WHERE expires_at<=:now"), {"now": now})
    conn.execute(
        text("DELETE FROM app.ops_receipt WHERE created_at<:limit"), {"limit": now - timedelta(days=1)}
    )
    conn.execute(
        text("""
        INSERT INTO app.ops_heartbeat(env,completed_at,config_version,invalid_events,partial)
        VALUES (:env,:now,:policy,:invalid,:partial)
        ON CONFLICT (env) DO UPDATE SET completed_at=:now,config_version=:policy,
            invalid_events=:invalid,partial=:partial
    """),
        dict(env=env, now=now, policy=POLICY, invalid=fifteen["invalid"], partial=partial or incomplete),
    )
    return signals


def _budget(config):
    price = config.get("OPS_DAILY_BUDGET")
    model = config.get("OPS_PRICED_MODEL")
    if not price and not model:
        return None, None
    amount = float(price or 0)
    if not safe_version(model) or not isfinite(amount) or amount <= 0:
        raise ValueError("Invalid daily budget configuration")
    return model, amount


def heartbeat(conn, env):
    status = freshness(conn, env, conn.scalar(text("SELECT clock_timestamp()")))
    if status["stale"]:
        return "STALE"
    return "PARTIAL" if status["collector_partial"] else "OK"


def run_cycles(db, env, *, cycles, interval, model, budget):
    failed = False
    index = 0
    while not cycles or index < cycles:
        started = time.monotonic()
        index += 1
        report = {"env": env, "policy": POLICY, "cycle": index}
        try:
            with db.engine.begin() as conn:
                signals = collect(conn, env, daily_budget=budget, priced_model=model)
                status = heartbeat(conn, env)
            report.update(status=status, firing=[s.rule for s in signals if s.firing])
        except Exception:
            # Emit no driver messages, connection details or raw events. Roll back and
            # let the next scheduled cycle retry in a new transaction.
            failed = True
            report.update(status="FAILED")
        elapsed = time.monotonic() - started
        print(json.dumps(dict(report, duration_ms=round(elapsed * 1000, 1))), flush=True)
        if not cycles or index < cycles:
            time.sleep(max(0, interval - elapsed))
    return int(failed)


def main():
    parser = argparse.ArgumentParser(description="Private monitoring worker")
    parser.add_argument("--env", required=True, choices=sorted(_ENVS))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--cycles", type=int, default=1, help="0 runs continuously")
    mode.add_argument("--check", action="store_true", help="Read heartbeat without collecting")
    parser.add_argument("--interval-seconds", type=int, default=60)
    args = parser.parse_args()
    if args.cycles < 0 or not 10 <= args.interval_seconds <= 240:
        parser.error("cycles must be nonnegative and interval must be 10..240 seconds")
    db = None
    try:
        db = Database(os.environ["OBSERVER_DATABASE_URL"], pool_size=1)
        if args.check:
            with db.engine.begin() as conn:
                conn.exec_driver_sql("SET TRANSACTION READ ONLY")
                conn.exec_driver_sql("SET LOCAL statement_timeout='5s'")
                status = heartbeat(conn, args.env)
            print(json.dumps({"env": args.env, "heartbeat": status}))
            return int(status != "OK")
        model, budget = _budget(os.environ)
        return run_cycles(
            db, args.env, cycles=args.cycles, interval=args.interval_seconds, model=model, budget=budget
        )
    except Exception:
        raise SystemExit("OPS_COLLECTION_FAILED") from None
    finally:
        if db:
            db.close()


if __name__ == "__main__":
    raise SystemExit(main())
