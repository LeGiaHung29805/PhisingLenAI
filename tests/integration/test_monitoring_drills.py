"""M-01 through M-04. Real PostgreSQL, no external notification or inference."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from sqlalchemy import text

from phisinglenai.observability.service import Telemetry
from phisinglenai.observability.worker import collect
from phisinglenai.persistence.grants import grant_cleanup
from scripts.ops_access import attest, revoke
from tests.integration.test_access import error, identity
from tests.integration.test_operations import LIST, MON, command, ok, window
from tests.integration.test_orchestrator import ANALYZE, HTML, case, request
from tests.integration.test_trace_detail import grant


def test_delayed_terminal_dedup_ttl_and_restricted_maintenance(case, identity, monkeypatch):
    _, support = grant(case, identity, "SUPPORT")
    telemetry = Telemetry(case.db.runtime.engine, env=case.settings.env)
    monkeypatch.setattr(telemetry, "_log", lambda _: None)
    start = datetime.now(UTC)
    trace = telemetry.start("analyze")
    trace.persist_receipt()
    trace.access(True)
    trace.finish(503, persist=False)
    query = window(**{"from": start.isoformat()})
    path = f"{LIST}/{trace.trace_id}"
    with case.client() as api:
        partial = ok(api.get(MON + "/summary", params=query, headers=support))
        assert partial["partial"] and partial["missing_terminal"] == 1 and not partial["completed"]
        assert partial["rate_5xx"] is None
        assert ok(api.get(path, headers=support))["attempt"]["status"] == "PARTIAL"
        # Re-delivery with identical event IDs is safe even though we are past the end of the window.
        assert telemetry._save(trace._events)
        assert telemetry._save(trace._events)
        completed = ok(api.get(MON + "/summary", params=query, headers=support))
        assert completed["failures_before_p1"] == completed["completed"] == 1
        assert completed["missing_terminal"] == 0 and completed["rate_5xx"] == 1
        assert len(ok(api.get(path, headers=support))["stages"]) == 3
        with case.db.owner.engine.begin() as db:
            db.execute(
                text(
                    "UPDATE app.trace_event SET occurred_at=now()-interval '31 days' WHERE trace_id=:id"
                ),
                {"id": trace.trace_id},
            )
        assert ok(api.get(path, headers=support))["stages"] == []
        with case.db.runtime.engine.begin() as db:
            assert not db.scalar(
                text("SELECT has_function_privilege('app.expire_operations'::regproc,'EXECUTE')")
            )
            assert not db.scalar(
                text("SELECT has_column_privilege('app.ops_incident','healthy_windows','UPDATE')")
            )
        with case.db.owner.engine.connect() as db:
            role = "cleaner_" + uuid4().hex
            db.exec_driver_sql("CREATE ROLE " + role)
            grant_cleanup(db.connection.driver_connection, role)
            db.exec_driver_sql("SET LOCAL ROLE " + role)
            assert not db.scalar(text("SELECT has_table_privilege('app.trace_event','SELECT')"))
            assert db.scalar(text("SELECT app.expire_operations()")) >= 3
            db.exec_driver_sql("RESET ROLE")
            assert (
                db.scalar(
                    text("SELECT count(*) FROM app.trace_event WHERE trace_id=:id"),
                    {"id": trace.trace_id},
                )
                == 0
            )


@pytest.mark.parametrize(
    "n,failed,status", [(100, 1, "NORMAL"), (120, 2, "FIRING"), (30, 2, "INSUFFICIENT")]
)
def test_real_windows_5xx(case, monkeypatch, n, failed, status):
    env = {100: "demo", 120: "replay", 30: "local"}[n]
    telemetry = Telemetry(case.db.runtime.engine, env=env)
    monkeypatch.setattr(telemetry, "_log", lambda _: None)
    events = []
    end = datetime.now(UTC)
    # Build independent windows in separate environments with an ingestion time before the collector.
    for i in range(n):
        trace = telemetry.start("analyze")
        trace.access(True)
        trace.finish(503 if i < failed else 200, persist=False)
        for e in trace._events:
            e["occurred_at"] = end - timedelta(seconds=120 - i / 2) + timedelta(milliseconds=e["seq"])
            events.append(e)
        telemetry._admit(trace._events[0])
    for i in range(0, len(events), 40):
        assert telemetry._save(events[i : i + 40])
    with case.db.owner.engine.begin() as conn:
        signals = collect(conn, env)
        http = next(s for s in signals if s.rule == "HTTP_5XX")
        assert (http.sample, http.status) == (n, status)
        assert http.observed == pytest.approx(failed / n)
        assert conn.scalar(
            text("SELECT count(*) FROM app.ops_incident WHERE rule='HTTP_5XX' AND env=:env"),
            {"env": env},
        ) == int(status == "FIRING")


def test_attested_restore_and_revoked_ticket(case, identity):
    _, release = grant(case, identity, "RELEASER")
    auditor, _ = grant(case, identity, "AUDITOR")
    env = case.settings.env
    path = MON + "/controls"
    with case.client() as api:
        value = ok(
            api.post(
                path,
                headers=release,
                json=command(expected_revision=0, component="EXPLAIN", enabled=False, reason="INCIDENT"),
            )
        )
        assert not value["explain_enabled"] and value["rag_enabled"]
        with case.db.owner.engine.begin() as conn:
            wrong = attest(conn, env=env, reviewer=auditor, action="SMOKE_RAG", sha256="1" * 64)
            valid = attest(conn, env=env, reviewer=auditor, action="SMOKE_EXPLAIN", sha256="2" * 64)
        body = command(
            expected_revision=1,
            component="EXPLAIN",
            enabled=True,
            evidence_id=str(wrong),
            reason="SMOKE_VERIFIED",
        )
        error(api.post(path, headers=release, json=body), 409)
        body["evidence_id"] = str(valid)
        assert ok(api.post(path, headers=release, json=body))["explain_enabled"]
        with case.db.owner.engine.begin() as conn:
            revoke(conn, env, release["X-Ticket-Ref"])
        error(api.post(path, headers=release, json=body), 403)


def test_d3_full_degradation_excludes_url_only_and_503(case, identity):
    _, support = grant(case, identity, "SUPPORT")
    start = datetime.now(UTC)
    with case.client() as api:
        ok(api.post(ANALYZE, json=request()))
        full = ok(api.post(ANALYZE, json=request(html=HTML)))
        assert full["mode"] == "B3" and full["status"] == "OK"
        with case.db.owner.connect() as conn:
            conn.execute("UPDATE app.model_bundle SET state='REVOKED' WHERE id='B3'")
        lower = ok(api.post(ANALYZE, json=request(html=HTML)))
        assert lower["mode"] == "B1" and lower["status"] == "DEGRADED"
    with case.client(use_stub=False) as api:
        error(api.post(ANALYZE, json=request(html=HTML)), 503)
        stats = ok(
            api.get(MON + "/summary", headers=support, params=window(**{"from": start.isoformat()}))
        )
        assert stats["requests"] == 4 and stats["assessments"] == 3 and stats["url_only"] == 1
        assert stats["full_requests"] == 2 and stats["degraded"] == 1 and stats["degraded_rate"] == 0.5
        assert stats["failures_before_p1"] == 1
        assert stats["signals"] == 0 and stats["grounding_rate"] is None
        steps = {v["stage"]: v for v in stats["stage_latency"]}
        assert steps["bundle_selected"]["n"] == 4 and steps["inference_finished"]["n"] == 3
        assert all(0 <= r["p50_ms"] <= r["p95_ms"] <= r["p99_ms"] for r in steps.values())


def test_ingress_reconciles_even_when_whole_trace_stream_is_missing(case, identity, monkeypatch):
    _, support = grant(case, identity, "SUPPORT")
    admitted = Telemetry(case.db.runtime.engine, env=case.settings.env)
    monkeypatch.setattr(admitted, "_log", lambda _: None)
    start = datetime.now(UTC) - timedelta(days=2)
    trace = admitted.start("verify_answer")
    trace._events[0]["occurred_at"] = start + timedelta(seconds=1)
    admitted._admit(trace._events[0])
    admitted._admit(trace._events[0])
    trace.finish(503, persist=False)
    trace._events[-1]["occurred_at"] = start + timedelta(seconds=2)
    params = {"from": start.isoformat(), "to": (start + timedelta(minutes=1)).isoformat()}
    with case.client() as api:
        before = ok(api.get(MON + "/summary", headers=support, params=params))
        assert before["partial"] and before["attempts"] == 0 and before["requests"] == 0
        assert before["ingress"]["expected"] == 1 and before["ingress"]["coverage"] == 0
        assert admitted._save(trace._events)
        after = ok(api.get(MON + "/summary", headers=support, params=params))
        assert after["ingress"]["complete"] == after["ingress"]["expected"] == 1
        assert after["ingress"]["coverage"] == 1 and after["ingress"]["events"] == 2
        assert after["ingress"]["late"] == 2
        assert after["ingress"]["unregistered"] == 0 and after["ingress"]["p95_ingest_ms"] is not None
        filtered = ok(api.get(MON + "/summary", headers=support, params={**params, "mode": "B3"}))
        assert filtered["ingress"] is None


def test_repair_must_be_owner_issued_independent_current_and_scoped(case, identity):
    from scripts.ops_access import report_violation

    _, support = grant(case, identity, "SUPPORT")
    actor, release = grant(case, identity, "RELEASER")
    reviewer, _ = grant(case, identity, "AUDITOR")
    env = case.settings.env
    with case.db.owner.engine.begin() as conn:
        conn.execute(text("INSERT INTO app.role_grant VALUES (:who,'AUDITOR')"), {"who": actor})
        a = report_violation(conn, env, "PRIVACY_BREACH")
        b = report_violation(conn, env, "ACCESS_BREACH")
    with case.db.runtime.engine.begin() as conn:
        assert not conn.scalar(text("SELECT has_table_privilege('app.ops_attestation','INSERT')"))
    with case.client() as api:

        def url(i):
            return f"{MON}/incidents/{i}/transition"

        for incident in (a, b):
            response = ok(
                api.post(
                    url(incident),
                    headers=support,
                    json=command(state="ACKNOWLEDGED", reason="INVESTIGATING", expected_revision=0),
                )
            )
            assert response["mitigation_reasons"] == ["REPAIRED"]

        with case.db.owner.engine.begin() as conn:

            def sign(owner, **kwargs):
                return attest(
                    conn, env=env, reviewer=owner, action="OPS_REPAIR", sha256="a" * 64, **kwargs
                )

            with pytest.raises(ValueError):
                sign(reviewer)
            with pytest.raises(ValueError):
                sign(reviewer, incident_id=uuid4())
            own = sign(actor, incident_id=a)
            other = sign(reviewer, incident_id=b)
            stale = sign(reviewer, incident_id=a)
            conn.execute(
                text("UPDATE app.principal SET revision=revision+1 WHERE id=:id"), {"id": reviewer}
            )
            good = sign(reviewer, incident_id=a)

        def submit(evidence, reason="REPAIRED"):
            return api.post(
                url(a),
                headers=release,
                json=command(
                    state="MITIGATED", reason=reason, expected_revision=1, evidence_id=str(evidence)
                ),
            )

        for ref in (own, other, stale):
            error(submit(ref), 409)
        error(submit(good, "ROLLED_BACK"), 409)
        result = ok(submit(good))
        assert result["revision"] == 2 and result["history"][-1]["evidence_id"] == str(good)
        _, closer = grant(case, identity, "RELEASER")
        with case.db.owner.engine.begin() as conn:
            from phisinglenai.observability.alerts import Signal, persist

            with pytest.raises(ValueError):
                attest(
                    conn,
                    env=env,
                    reviewer=actor,
                    action="RESOLUTION_CHECK",
                    incident_id=a,
                    sha256="c" * 64,
                )
            check = attest(
                conn,
                env=env,
                reviewer=reviewer,
                action="RESOLUTION_CHECK",
                incident_id=a,
                sha256="c" * 64,
            )
            # Use the collector and back-date only the recovery clock to exercise
            # two disjoint five-minute checks without a ten-minute sleep.
            collect(conn, env)
            now = conn.scalar(text("SELECT clock_timestamp()"))
            conn.execute(
                text("""UPDATE app.ops_incident SET checked_at=:start, healthy_since=:start,
                healthy_windows=0 WHERE id=:id"""),
                {"id": a, "start": now - timedelta(minutes=10)},
            )
            healthy = Signal("PRIVACY_BREACH", "P0", "RELEASER", 0, 0, False)
            for minutes in (5, 0):
                persist(conn, env, now - timedelta(minutes=minutes), healthy)
        ready = command(state="RESOLVED", reason="VERIFIED", expected_revision=2, evidence_id=str(check))
        error(api.post(url(a), headers=release, json=ready), 403)
        error(api.post(url(a), headers=closer, json={**ready, "evidence_id": str(good)}), 409)
        resolved = ok(api.post(url(a), headers=closer, json=ready))
        assert resolved["state"] == "RESOLVED" and resolved["revision"] == 3
        assert [step["evidence_id"] for step in resolved["history"]] == [None, str(good), str(check)]


def test_critical_signals_use_ingestion_window_and_full_history(case, monkeypatch):
    from phisinglenai.observability.worker import _critical

    env = "replay"
    telemetry = Telemetry(case.db.runtime.engine, env=env)
    monkeypatch.setattr(telemetry, "_log", lambda _: None)
    root = uuid4()
    start = datetime.now(UTC)

    def dispatch():
        trace = telemetry.start("verify_answer")
        trace.link_root(root)
        trace.agent("dispatch_committed", "SENT")
        trace.finish(200, persist=False)
        for event in trace._events:
            event["occurred_at"] -= timedelta(minutes=45)
        assert telemetry._save(trace._events)
        return trace

    first = dispatch()
    with case.db.owner.engine.begin() as db:
        boundary = db.scalar(text("SELECT clock_timestamp()"))
        assert not _critical(db, env, start, boundary)
        assert telemetry._save(first._events)  # A repeated delivery is not a second dispatch.
        assert not _critical(db, env, boundary, datetime.now(UTC))
        dispatch()
        missing = telemetry.start("admin_users")
        missing.finish(200, persist=False)
        for event in missing._events:
            event["occurred_at"] -= timedelta(minutes=45)
        assert telemetry._save(missing._events)
        db.execute(
            text("""INSERT INTO app.audit_event
            (trace_id,action,resource,reason,result,env)
            VALUES (:ref,'USERS_READ','ADMIN','OPERATIONS','ALLOW','test')"""),
            {"ref": missing.trace_id},
        )
        end = db.scalar(text("SELECT clock_timestamp()"))
        assert set(_critical(db, env, boundary, end)) == {"DUPLICATE_DISPATCH", "MISSING_AUDIT"}
        assert not _critical(db, env, end, end + timedelta(minutes=1))
        # Older deployments did not yet audit every read with an environment.
        cutoff = db.scalar(text("SELECT activated_at FROM app.audit_namespace"))
        db.execute(
            text("""UPDATE app.trace_event SET ingested_at=:when WHERE trace_id=:trace"""),
            {"when": cutoff - timedelta(seconds=1), "trace": missing.trace_id},
        )
        assert "MISSING_AUDIT" not in _critical(db, env, cutoff - timedelta(minutes=5), end)


def test_partial_ingress_cannot_clear_critical_and_observed_violation_still_fires(case):
    env = "demo"
    telemetry = Telemetry(case.db.runtime.engine, env=env)
    event = telemetry.start("analyze")
    event._events[0]["occurred_at"] -= timedelta(minutes=1)
    event.persist_receipt()
    with case.db.owner.engine.begin() as db:
        db.execute(text("INSERT INTO app.ops_violation(env,rule) VALUES ('demo','P1_CHANGED')"))
        status = {s.rule: s.status for s in collect(db, env)}
        assert status["P1_CHANGED"] == "FIRING"
        assert status["MISSING_AUDIT"] == "INSUFFICIENT"
    event.finish(503, persist=False)
    event._events[-1]["occurred_at"] -= timedelta(minutes=1)
    assert telemetry._save(event._events)
    with case.db.owner.engine.begin() as db:
        status = {s.rule: s.status for s in collect(db, env)}
        assert status["MISSING_AUDIT"] == "NORMAL"
