"""M11 authorization, terminal accounting and incident drills on the restricted runtime."""

import re
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

from sqlalchemy import text

from phisinglenai.api.main import BASE
from tests.api.test_integration_contract import API, schema_for
from tests.integration.test_access import error, identity
from tests.integration.test_orchestrator import ANALYZE, case, request
from tests.integration.test_trace_detail import grant, ticket

ADMIN = "/api/v1/admin"
MON = ADMIN + "/monitoring"
LIST = MON + "/traces"
USERS = ADMIN + "/users"
FEEDBACK = ADMIN + "/feedback"


def ok(response, code=200):
    assert response.status_code == code, response.text
    assert response.headers["cache-control"] == "no-store"
    payload = response.json()
    if response.request.url.path.startswith(ADMIN + "/"):
        path = re.sub(r"/[0-9a-f-]{36}(?=/|$)", "/{id}", response.request.url.path)
        operation = API["paths"][path][response.request.method.lower()]
        ref = operation["responses"][str(code)]["content"]["application/json"]["schema"]["$ref"]
        schema_for(ref.split("/")[-1]).validate(payload)
    return payload


def window(**kwargs):
    now = datetime.now(UTC)
    return {"from": (now - timedelta(minutes=5)).isoformat(), "to": now.isoformat(), **kwargs}


def command(**kwargs):
    return {"idempotency_key": str(uuid4()), "reason": "REVIEWED", **kwargs}


def test_503_to_diagnosis_and_visibility(case, identity):
    actor, support = grant(case, identity, "SUPPORT")
    _, auditor = grant(case, identity, "AUDITOR")
    with case.client(use_stub=False) as client:
        start = datetime.now(UTC)
        target = str(error(client.post(ANALYZE, json=request()), 503))
        query = window(**{"from": start.isoformat()})
        summary = ok(client.get(MON + "/summary", headers=support, params=query))
        assert summary["stale"] and summary["collector_age_s"] is None
        assert summary["assessments"] == 0 and summary["degraded_rate"] is None
        assert summary["requests"] == summary["completed"] == summary["errors_before_p1"] == 1
        assert summary["failures_before_p1"] == 1 and summary["rate_5xx"] == 1
        assert summary["stages"] == [{"code": "bundle_selected", "n": 1}]
        assert summary["low_volume"] and not summary["partial"]
        for headers in (support, auditor):
            page = ok(
                client.get(
                    LIST,
                    headers=headers,
                    params={
                        **query,
                        "before_p1": True,
                        "stage": "bundle_selected",
                        "reason": "NOT_READY",
                        "min_ms": 0,
                    },
                )
            )
            assert len(page["items"]) == 1 and page["items"][0]["trace_id"] == target
            detail = ok(client.get(LIST + "/" + target, headers=headers))
            assert detail["attempt"] == page["items"][0]
            assert detail["events"][0]["seq"] == 1
            assert detail["events"][-1]["status"] == "ERROR"
            assert "secret-marker" not in str(detail) + str(page) + str(summary)
            assert all(not t["duration_ms"] or t["duration_ms"] >= 0 for t in detail["events"])
        error(client.get(LIST, headers=identity[1](actor), params=query), 403)
        error(client.get(LIST + "/" + target, headers=identity[1](actor)), 403)
        error(client.get(LIST, params=query), 403)
        error(client.get(LIST, headers=support, params={**query, "env": "production"}), 403)
        error(client.get(LIST, headers=support, params={**query, "from": "2020-01-01"}), 422)
        error(client.get(LIST, headers=support, params={**query, "limit": 101}), 422)
        with case.db.owner.connect() as db:
            assert (
                db.execute(
                    """SELECT count(*) FROM app.audit_event
                WHERE result='DENY' AND actor_id=%s""",
                    (actor,),
                ).fetchone()[0]
                >= 5
            )


def test_ticketed_read_comparison_and_cursor(case, identity):
    actor, support = grant(case, identity, "SUPPORT")
    _, other = grant(case, identity, "SUPPORT")
    with case.client() as client:
        start = datetime.now(UTC)
        ids = [ok(client.post(ANALYZE, json=request()))["trace_id"] for _ in range(3)]
        q = window(**{"from": start.isoformat()}, mode="B1", limit=1)
        for wrong in ({**q, "ticket": "unguarded"}, {**q, "mode": ["B1", "B3"]}):
            response = client.get(LIST, params=wrong, headers=support)
            error(response, 422)
            assert "unguarded" not in response.text
        page = ok(client.get(LIST, params=q, headers=support))
        assert page["items"][0]["trace_id"] == ids[-1]
        assert page["items"][0]["versions"]["kb"] == case.release
        cursor = page["next_cursor"]
        assert cursor
        after = {**q, "cursor": cursor}
        error(client.get(LIST, params=after, headers=other), 409)
        forged = {**q, "cursor": cursor.replace(".1.", ".2.")}
        error(client.get(LIST, params=forged, headers=support), 409)
        ok(client.post(ANALYZE, json=request()))
        error(client.get(LIST, params={**after, "mode": "B3"}, headers=support), 409)
        with case.db.owner.connect() as db:
            db.execute("DELETE FROM app.trace_event WHERE trace_id=%s", (ids[1],))
        next_page = ok(client.get(LIST, params=after, headers=support))
        assert next_page["as_of"] == page["as_of"]
        assert next_page["items"][0]["trace_id"] == ids[1]
        scoped = {**support, **ticket(case, actor, "SUPPORT", root=UUID(ids[0]))}
        assert [r["trace_id"] for r in ok(client.get(LIST, params=q, headers=scoped))["items"]] == ids[
            :1
        ]
        error(client.get(LIST + "/" + ids[2], headers=scoped), 404)
        compare = {"left": ids[0], "right": ids[2]}
        error(client.get(MON + "/compare", params=compare, headers=scoped), 404)
        result = ok(client.get(MON + "/compare", params=compare, headers=support))
        assert [r["trace_id"] for r in result["items"]] == [ids[0], ids[2]]
        with case.db.owner.connect() as db:
            db.execute(
                "UPDATE app.access_ticket SET revoked_at=now() WHERE id=%s", (support["X-Ticket-Ref"],)
            )
        error(client.get(LIST, params=after, headers=support), 403)
        error(client.get(LIST + "/" + ids[0], headers=support), 403)


def test_permission_change_replay_and_two_people(case, identity):
    user = case.owner
    release, first = grant(case, identity, "RELEASER")
    _, second = grant(case, identity, "RELEASER")
    agent, support = grant(case, identity, "SUPPORT")
    with case.client() as client:
        error(client.get(ADMIN + "/access"), 403)
        assert set(ok(client.get(ADMIN + "/access", headers=first))["roles"]) == {"RELEASER"}
        reading = {**support, **ticket(case, agent, "SUPPORT", subject=user)}
        error(client.get(USERS, headers=support), 404)
        error(client.get(USERS, headers=reading), 422)
        error(client.get(USERS, headers=reading, params={"search": release}), 404)
        row = ok(client.get(USERS, headers=reading, params={"search": user}))["items"][0]
        assert row["roles"] == ["USER"] and str(user) not in row["subject_masked"]
        assert "subject" not in row
        state = command(state="DISABLED", expected_revision=0)
        error(client.patch(f"{USERS}/{release}/state", headers=first, json=state), 403)
        path = f"{USERS}/{user}"
        error(client.patch(path + "/state", headers=support, json=state), 403)
        error(
            client.patch(path + "/state", headers=first, json={**state, "reason": "SECRET_MARKER"}), 422
        )
        changed = ok(client.patch(path + "/state", headers=first, json=state))
        assert changed["state"] == "DISABLED" and changed["revision"] == 1
        assert ok(client.patch(path + "/state", headers=first, json=state)) == changed
        error(client.patch(path + "/state", headers=first, json={**state, "state": "ACTIVE"}), 409)
        error(
            client.patch(
                path + "/state", headers=first, json=command(state="ACTIVE", expected_revision=0)
            ),
            409,
        )
        error(client.post(ANALYZE, json=request()), 403)
        ok(
            client.patch(
                path + "/state", headers=first, json=command(state="ACTIVE", expected_revision=1)
            )
        )
        roles = command(roles=["USER", "RELEASER"], expected_revision=2)
        error(client.put(path + "/roles", headers=first, json=roles), 403)
        proposal = ok(
            client.post(
                path + "/proposals", headers=first, json={**roles, "idempotency_key": str(uuid4())}
            )
        )
        assert not proposal["can_approve"] and "RELEASER" not in proposal["roles"]
        error(client.put(path + "/roles", headers=first, json=roles), 403)
        error(client.put(path + "/roles", headers=second, json={**roles, "roles": ["RELEASER"]}), 403)
        authorized = ok(client.put(path + "/roles", headers=second, json=roles))
        assert authorized["roles"] == ["RELEASER", "USER"] and authorized["revision"] == 3
        error(client.get(ADMIN + "/access"), 401)  # A pre-grant token never gains the new role.
        ok(
            client.put(
                f"{USERS}/{agent}/roles",
                headers=first,
                json=command(roles=["USER"], expected_revision=0),
            )
        )
        error(client.get(LIST, params=window(), headers=support), 403)
        with case.db.runtime.engine.begin() as db:
            assert not db.scalar(
                text("SELECT has_function_privilege('app.apply_principal'::regproc,'EXECUTE')")
            )


def test_review_is_not_a_label_and_audit_failure_rolls_back(case, identity):
    _, support = grant(case, identity, "SUPPORT")
    _, reviewer = grant(case, identity, "KB_REVIEWER")
    with case.client() as client:
        aid = ok(client.post(ANALYZE, json=request()))["assessment_id"]
        response = ok(
            client.post(
                BASE + "/feedback",
                json={
                    "assessment_id": aid,
                    "kind": "UNCLEAR",
                    "target": "ASSESSMENT",
                    "idempotency_key": str(uuid4()),
                },
            ),
            202,
        )
        key = response["feedback_id"]
        path = FEEDBACK + "/" + key + "/review"
        body = command(decision="REVIEWED")
        error(client.post(path, json=body), 403)
        rows = ok(client.get(FEEDBACK, headers=reviewer))["items"]
        row = next(r for r in rows if r["id"] == key)
        assert row["state"] == "PENDING" and "assessment_id" not in row and "owner_id" not in row
        with case.db.owner.connect() as db:
            db.execute("""ALTER TABLE app.audit_event ADD CONSTRAINT reject_review
                       CHECK (action <> 'FEEDBACK_REVIEW') NOT VALID""")
        try:
            error(client.post(path, headers=support, json=body), 503)
        finally:
            with case.db.owner.connect() as db:
                db.execute("ALTER TABLE app.audit_event DROP CONSTRAINT reject_review")
        reviewed = ok(client.post(path, headers=support, json=body))
        assert reviewed == {**row, "state": "REVIEWED"}
        assert ok(client.post(path, headers=support, json=body)) == reviewed
        error(client.post(path, headers=reviewer, json=body), 409)
        with case.db.owner.connect() as db:
            assert not db.execute(
                "SELECT FROM app.reviewed_outcome WHERE assessment_id=%s", (aid,)
            ).fetchall()


def collect(case, at=None):
    from phisinglenai.observability.worker import collect as run

    with case.db.owner.engine.begin() as conn:
        return run(conn, case.settings.env, now=at)


def test_collector_minimum_privileges(case):
    from phisinglenai.observability.worker import collect as run
    from phisinglenai.persistence.grants import grant_observer

    role = "observer_" + uuid4().hex
    with case.db.owner.engine.connect() as conn:
        # Everything including the test role and its grants rolls back on exit.
        conn.exec_driver_sql("SELECT 1")
        conn.exec_driver_sql("CREATE ROLE " + role)
        grant_observer(conn.connection.driver_connection, role)
        conn.exec_driver_sql("SET LOCAL ROLE " + role)
        assert not conn.scalar(text("SELECT has_table_privilege('app.principal','SELECT')"))
        assert not conn.scalar(text("SELECT has_table_privilege('app.assessment','UPDATE')"))
        assert not conn.scalar(text("SELECT has_table_privilege('app.audit_event','SELECT')"))
        assert not conn.scalar(
            text("SELECT has_column_privilege('app.audit_namespace','salt','SELECT')")
        )
        assert not conn.scalar(text("SELECT has_table_privilege('app.context_proposal','SELECT')"))
        assert not conn.scalar(text("SELECT has_table_privilege('app.context_event','SELECT')"))
        assert not conn.scalar(
            text("SELECT has_column_privilege('app.ops_context_reply','event_id','SELECT')")
        )
        assert conn.scalar(
            text("SELECT has_column_privilege('app.ops_context_reply','attempt_id','SELECT')")
        )
        assert conn.scalar(text("SELECT has_table_privilege('app.ops_proposal_lifecycle','SELECT')"))
        assert not conn.scalar(text("SELECT has_table_privilege('app.ops_proposal_close','INSERT')"))
        assert run(conn, case.settings.env)
        conn.rollback()


def test_worker_insufficient_repeated_trigger_incident_and_control(case, identity):
    from phisinglenai.observability.alerts import Signal, persist

    _, support = grant(case, identity, "SUPPORT")
    _, release = grant(case, identity, "RELEASER")
    reviewer, auditor = grant(case, identity, "AUDITOR")
    env = case.settings.env
    now = datetime.now(UTC)
    first = now - timedelta(minutes=22)
    code = "LOOKUP_ERROR"
    with case.db.owner.engine.begin() as db:
        signal = Signal(code, "P1", "SUPPORT", 0.10, 100, True)
        incident = persist(db, env, first, signal)
        assert incident == persist(db, env, first + timedelta(minutes=1), signal)
        assert incident == persist(db, env, first + timedelta(minutes=16), signal)
        assert (
            db.scalar(text("SELECT occurrences FROM app.ops_incident WHERE id=:id"), {"id": incident})
            == 2
        )
    path = f"{MON}/incidents/{incident}/transition"
    with case.client() as api:
        ack = command(expected_revision=0, reason="INVESTIGATING", state="ACKNOWLEDGED")
        error(api.post(path, headers=auditor, json=ack), 403)
        error(api.post(path, headers=release, json=ack), 403)
        assert ok(api.post(path, headers=support, json=ack))["revision"] == 1
        assert ok(api.post(path, headers=support, json=ack))["revision"] == 1
        assert ok(api.get(MON + "/controls", headers=auditor))["revision"] == 0
        control = command(expected_revision=0, component="RAG", enabled=False, reason="INCIDENT")
        error(api.post(MON + "/controls", json=control, headers=support), 403)
        response = api.post(MON + "/controls", json=control, headers=release)
        assert not ok(response)["rag_enabled"]
        mitigation = command(
            expected_revision=1, state="MITIGATED", reason="ISOLATED", evidence_id=str(uuid4())
        )
        error(api.post(path, headers=release, json=mitigation), 409)
        mitigation["evidence_id"] = response.headers["x-trace-id"]
        assert ok(api.post(path, headers=release, json=mitigation))["revision"] == 2
        resolution = command(expected_revision=2, state="RESOLVED", reason="VERIFIED")
        error(api.post(path, headers=release, json=resolution), 409)
        error(
            api.post(
                MON + "/controls",
                headers=release,
                json=command(
                    expected_revision=1,
                    component="RAG",
                    enabled=True,
                    reason="SMOKE_VERIFIED",
                    evidence_id=str(uuid4()),
                ),
            ),
            409,
        )
        collect(case, now)
        status = ok(api.get(MON + "/incidents", headers=support))
        assert not status["stale"] and status["signals"]
        assert next(r for r in status["signals"] if r["rule"] == "HTTP_5XX")["status"] == "INSUFFICIENT"
        assert any(r["rule"] == code for r in status["items"])
        # Two previously completed, independent windows. Never count worker retries as a window.
        with case.db.owner.engine.begin() as db:
            db.execute(
                text("""UPDATE app.ops_incident SET healthy_windows=0,checked_at=:start,
                            healthy_since=:start WHERE id=:id"""),
                {"id": incident, "start": now - timedelta(minutes=30)},
            )
            healthy = Signal(code, "P1", "SUPPORT", 0.01, 75, False)
            for minutes, expected in [
                (-29, 0),
                (-25, 0),
                (-20, 0),
                (-15, 1),
                (-15, 1),
                (-10, 1),
                (-5, 1),
                (0, 2),
            ]:
                persist(db, env, now + timedelta(minutes=minutes), healthy)
                assert (
                    db.scalar(
                        text("SELECT healthy_windows FROM app.ops_incident WHERE id=:id"),
                        {"id": incident},
                    )
                    == expected
                )
        # Healthy windows do not substitute for an independent regression check.
        error(api.post(path, headers=release, json=resolution), 409)
        from scripts.ops_access import attest

        with case.db.owner.engine.begin() as db:
            receipt = attest(
                db,
                env=env,
                reviewer=reviewer,
                action="RESOLUTION_CHECK",
                incident_id=incident,
                sha256="7" * 64,
            )
            db.execute(text("UPDATE app.ops_heartbeat SET partial=true WHERE env=:env"), {"env": env})
        resolution["evidence_id"] = str(receipt)
        error(api.post(path, headers=release, json=resolution), 409)
        with case.db.owner.engine.begin() as db:
            db.execute(text("UPDATE app.ops_heartbeat SET partial=false WHERE env=:env"), {"env": env})
        closed = ok(api.post(path, headers=release, json=resolution))
        assert closed["state"] == "RESOLVED"
        assert [row["evidence_id"] for row in closed["history"]] == [
            None,
            mitigation["evidence_id"],
            str(receipt),
        ]
        audit_page = ok(api.get(ADMIN + "/audit-events", headers=auditor))
        assert any(r["action"] == "INCIDENT_TRANSITION" for r in audit_page["items"])
        assert "actor_id" not in str(audit_page) and "ticket_id" not in str(audit_page)
        logged = next(
            r
            for r in audit_page["items"]
            if r["action"] == "INCIDENT_TRANSITION" and r["result"] == "COMMITTED"
        )
        assert len(logged["actor_ref"]) == len(logged["resource_ref"]) == 24
        filters = {k: logged[k] for k in ("action", "trace_id", "resource_ref", "actor_ref", "result")}
        path_log = ADMIN + "/audit-events"
        assert ok(api.get(path_log, headers=auditor, params=window(**filters)))["items"] == [logged]
        error(api.get(path_log, headers=auditor, params={"actor_ref": "invalid"}), 422)
        error(api.get(path_log, headers=auditor, params={"from": now.isoformat()}), 422)
        error(
            api.get(
                path_log,
                headers=auditor,
                params=window(**{"from": (now - timedelta(days=8)).isoformat()}),
            ),
            422,
        )
        final = ok(
            api.get(MON + "/incidents", headers=auditor, params={"severity": "P1", "state": "RESOLVED"})
        )
        timeline = next(item["history"] for item in final["items"] if item["id"] == str(incident))
        assert [step["state"] for step in timeline] == ["ACKNOWLEDGED", "MITIGATED", "RESOLVED"]
        error(api.get(ADMIN + "/audit-events", headers=support), 403)
        with case.db.owner.engine.begin() as db:
            assert persist(db, env, now + timedelta(minutes=1), signal) != incident
            db.execute(text("UPDATE app.ops_heartbeat SET completed_at=now()-interval '301 seconds'"))
        assert ok(api.get(MON + "/summary", headers=support, params=window()))["stale"]
