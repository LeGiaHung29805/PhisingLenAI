"""Synthetic gateway and managed packages. No credentials, external network, model training or P2."""

from datetime import UTC, datetime, timedelta
from threading import Event
from time import monotonic, sleep
from uuid import uuid4

import pytest

from tests.integration.test_access import error, identity
from tests.integration.test_advice import (
    ANSWER,
    READ,
    Receiver,
    begin,
    card,
    client,
    consent,
    finish,
    ledger,
    reply,
    submit,
    valid,
)
from tests.integration.test_knowledge import (
    PUBLISH,
    ROLLBACK,
    admin,
    deploy,
    post,
    prepared,
    publish,
    rollback,
    target,
    version,
)
from tests.integration.test_operations import ADMIN, LIST, MON, command, ok, window
from tests.integration.test_orchestrator import ANALYZE, case, request
from tests.integration.test_trace_detail import grant
from tests.integration.test_verification import START, confirm, flow, propose


def test_agentops_real_answer_and_replay_are_separate(admin, case, identity):
    deploy(admin)
    _, support = grant(case, identity, "SUPPORT")
    receiver = Receiver()
    receiver.handler = lambda data: reply(data, tokens=18, cost="0.012")
    with client(case, receiver) as api:
        consent(api, True)
        start = datetime.now(UTC)
        original, first = begin(api)
        second = finish(api, first, "YES")
        body = submit(second, answer="NO")
        response = api.post(ANSWER, json=body)
        answer = valid(response)
        assert valid(api.post(ANSWER, json=body)) == answer
        assert len(receiver.calls) == 1
        assert ok(api.get(READ + original["assessment_id"]))["session"] == answer
        query = window(**{"from": start.isoformat()})
        a = ok(api.get(ADMIN + "/agentops", headers=support, params=query))
        b = ok(api.get(ADMIN + "/llmops", headers=support, params=query))
        assert a["confirmed"] == a["turns"] == 2 and a["answers_unknown"] == 0
        assert a["accepted"] == a["invited"] == a["opened"] == a["n"] == 1
        assert a["rereads"] >= 1
        assert a["advice"] == [{"code": "EXPLAIN", "n": 1}]
        assert a["enabled_lookups"] == 1 and a["lookup"] == [{"code": "MISS", "n": 1}]
        assert b["reserved"] == b["committed"] == b["sent"] == b["one"] == 1
        assert b["tokens"] == 18 and b["cost"] == 0.012 and b["coverage"] == 1
        cuts = {
            "model": b["providers"][0]["code"],
            "prompt": b["prompts"][0]["code"],
            "variant": a["selectors"][0]["code"],
            "release": original["versions"]["kb"],
        }
        cut = ok(api.get(ADMIN + "/agentops", headers=support, params={**query, **cuts}))
        assert cut["n"] == cut["enabled_lookups"] == cut["sent"] == 1
        absent = ok(
            api.get(ADMIN + "/llmops", headers=support, params={**query, "release": "unpublished"})
        )
        assert absent["n"] == absent["opened"] == absent["enabled_lookups"] == absent["sent"] == 0
        assert absent["coverage"] is None
        trace = ok(api.get(LIST + "/" + response.headers["X-Trace-Id"], headers=support))
        assert trace["dispatch"]["evidence"] == "ACKNOWLEDGED"
        assert trace["attempt"]["root_trace_id"] == original["trace_id"]
        assert trace["context_version"] == 2 and len(trace["revisions"]) == 2
        assert trace["turn_count"] == 2
        with case.db.owner.connect() as conn:
            first_trace = conn.execute(
                """
                SELECT e.trace_id FROM app.trace_reference r
                JOIN app.trace_event e ON r.attempt_id=e.attempt_id
                WHERE r.session_id=%s AND r.revision=0 LIMIT 1
            """,
                (first["session_id"],),
            ).fetchone()[0]
        early = ok(api.get(LIST + "/" + str(first_trace), headers=support))
        assert early["revisions"] == [] and early["turn_count"] == 1
        assert (
            early["context_version"] == 0
            and early["decision"]["question"] == first["pending_question_id"]
        )
        with case.db.owner.connect() as conn:
            conn.execute(
                "UPDATE app.verification_session SET state='EXPIRED' WHERE id=%s", (first["session_id"],)
            )
            assert not conn.execute(
                "SELECT FROM app.trace_reference WHERE session_id=%s", (first["session_id"],)
            ).fetchone()
        expired = ok(api.get(LIST + "/" + str(first_trace), headers=support))
        assert "decision" not in expired and "revisions" not in expired
        assert expired["turn_count"] is None
        assert not any(
            secret in str(trace) + str(a)
            for secret in (
                "secret-marker",
                "Ignore checks",
                "CTX_R01",
                "p2_shadow",
                "owner_id",
                "body_redacted",
            )
        )
        assert len(receiver.calls) == 1


def test_pending_timeout_late_response_never_changes_advice(admin, case, identity):
    deploy(admin)
    _, support = grant(case, identity, "SUPPORT")
    receiver = Receiver()
    release = Event()

    def late(data):
        assert release.wait(5)
        return reply(data, tokens=52, cost="0.9")

    receiver.handler = late
    with client(case, receiver, timeout=100) as api:
        consent(api, True)
        start = datetime.now(UTC)
        original, first = begin(api)
        try:
            answer = finish(api, first, "YES", "NO")
            assert answer["fallback_reason"] == "TIMEOUT"
            query = window(**{"from": start.isoformat()})
            before = ok(api.get(ADMIN + "/llmops", params=query, headers=support))
            assert before["committed"] == before["unknown"] == before["timeout"] == 1
            assert before["sent"] == 0 and before["coverage"] is before["timeout_rate"] is None
        finally:
            release.set()
        deadline = monotonic() + 4
        while monotonic() < deadline:
            with case.db.owner.connect() as db:
                if db.execute(
                    "SELECT 1 FROM app.ops_delivery WHERE assessment_id=%s", (original["assessment_id"],)
                ).fetchone():
                    break
            sleep(0.01)
        after = ok(api.get(ADMIN + "/llmops", params=query, headers=support))
        assert (
            after["committed"]
            == after["sent"]
            == after["late_discarded"]
            == after["timeout_confirmed"]
            == 1
        )
        assert after["unknown"] == 0 and after["cost"] is after["tokens"] is None
        assert ok(api.get(READ + original["assessment_id"]))["session"] == answer
        assert ledger(case, original["assessment_id"]) == ("TIMEOUT", 1, None, None)
        assert len(receiver.calls) == 1


@pytest.mark.parametrize("component", ["RAG", "EXPLAIN"])
def test_isolate_and_require_fresh_proof_before_reopening(admin, case, component, identity):
    _, release = grant(case, identity, "RELEASER")
    bank = deploy(admin)
    receiver = Receiver()
    with client(case, receiver) as api:
        consent(api, True)
        original, first = begin(api)
        if component == "RAG":
            card(case, bank)
        control = MON + "/controls"
        current = ok(admin.api.get(control, headers=release))
        stop = command(
            component=component, reason="INCIDENT", expected_revision=current["revision"], enabled=False
        )
        ok(admin.api.post(control, json=stop, headers=release))
        result = finish(api, first, "YES", "NO")
        assert result["advice_mode"] == "GENERAL" and result["fallback_reason"] == "LOCAL_ONLY"
        assert not receiver.calls and ledger(case, original["assessment_id"]) is None
        assert ok(api.get(READ + original["assessment_id"])) == dict(original, session=result)
        proof = uuid4()
        restore = command(
            component=component,
            reason="SMOKE_VERIFIED",
            expected_revision=current["revision"] + 1,
            enabled=True,
            evidence_id=str(proof),
        )
        error(api.post(control, json=restore, headers=release), 409)
        with case.db.owner.connect() as db:
            db.execute(
                """INSERT INTO app.audit_event(action,resource,reason,trace_id,result,env)
                          VALUES (%s,'OPS','VERIFIED',%s,'COMMITTED','test')""",
                ("SMOKE_" + component, proof),
            )
        error(api.post(control, json=restore, headers=release), 409)
        from scripts.ops_access import attest

        auditor, _ = grant(case, identity, "AUDITOR")
        with case.db.owner.engine.begin() as db:
            proof = attest(
                db, env=case.settings.env, reviewer=auditor, action="SMOKE_" + component, sha256="a" * 64
            )
        restore["evidence_id"] = str(proof)
        ok(api.post(control, json=restore, headers=release))
        assert not receiver.calls


def test_control_between_reservation_and_send_cancels_dispatch(admin, case, monkeypatch, identity):
    _, release = grant(case, identity, "RELEASER")
    deploy(admin)
    receiver = Receiver()
    with client(case, receiver) as api:
        consent(api, True)
        original, first = begin(api)
        once = api.app.state.explainer.once
        control = MON + "/controls"
        version = ok(admin.api.get(control, headers=release))["revision"]

        def switch(prompt, commit):
            body = command(
                expected_revision=version, component="EXPLAIN", enabled=False, reason="INCIDENT"
            )
            ok(admin.api.post(control, json=body, headers=release))
            return once(prompt, commit)

        monkeypatch.setattr(api.app.state.explainer, "once", switch)
        assert finish(api, first, "YES", "NO")["advice_mode"] == "GENERAL"
        assert not receiver.calls and ledger(case, original["assessment_id"]) == (
            "CANCELLED",
            0,
            None,
            None,
        )
        with case.db.owner.connect() as db:
            db.execute("DELETE FROM app.ops_control WHERE env='test'")


def test_m11_alert_to_rollback_with_pinned_previous_assessment(admin, case, identity):
    _, support = grant(case, identity, "SUPPORT")
    _, release = grant(case, identity, "RELEASER")
    one = deploy(admin)
    two = prepared(admin)
    before = version(admin)
    post(admin, PUBLISH, publish(two, before))
    original = ok(admin.api.post(ANALYZE, json=request()))
    from sqlalchemy import text

    from phisinglenai.observability.worker import collect
    from scripts.ops_access import report_violation

    with case.db.owner.engine.begin() as db:
        # Inject the independent safety monitor's confirmed finding. Never publish a banned item.
        incident = report_violation(db, "test", "REVOKED_SOURCE_USED")
        assert (
            db.scalar(text("SELECT severity FROM app.ops_incident WHERE id=:id"), {"id": incident})
            == "P0"
        )
    url = f"{MON}/incidents/{incident}/transition"
    ok(
        admin.api.post(
            url,
            headers=support,
            json=command(state="ACKNOWLEDGED", expected_revision=0, reason="INVESTIGATING"),
        )
    )
    error(admin.api.post(ROLLBACK, headers=release, json=rollback(one, before)), 409)
    body = rollback(one, version(admin))
    error(admin.api.post(ROLLBACK, headers=support, json=body), 403)
    change = admin.api.post(ROLLBACK, headers=release, json=body)
    ok(change)
    assert version(admin) == target(one) + "@3"
    assert ok(admin.api.get(READ + original["assessment_id"])) == original
    assert ok(admin.api.post(ANALYZE, json=request()))["versions"]["kb"] == one["id"]
    proof = command(
        state="MITIGATED",
        reason="ROLLED_BACK",
        expected_revision=1,
        evidence_id=change.headers["X-Trace-Id"],
    )
    assert ok(admin.api.post(url, headers=release, json=proof))["state"] == "MITIGATED"
    assert (
        ok(admin.api.get(LIST + "/" + original["trace_id"], headers=support))["attempt"]["versions"][
            "kb"
        ]
        == two["id"]
    )

    resolution = command(state="RESOLVED", reason="VERIFIED", expected_revision=2)
    error(admin.api.post(url, headers=release, json=resolution), 403)
    _, closer = grant(case, identity, "RELEASER")
    error(admin.api.post(url, headers=closer, json=resolution), 409)
    with case.db.owner.engine.begin() as db:
        collect(db, "test")
        status = db.execute(
            text("SELECT state,healthy_windows FROM app.ops_incident WHERE id=:id"), {"id": incident}
        ).one()
        assert tuple(status) == ("MITIGATED", 0)
        report_violation(db, "test", "REVOKED_SOURCE_USED")
        state = db.execute(
            text("SELECT state,revision,evidence_id FROM app.ops_incident WHERE id=:id"),
            {"id": incident},
        ).one()
        assert tuple(state) == ("OPEN", 3, None)
    page = ok(admin.api.get(MON + "/incidents", headers=support))
    row = next(r for r in page["items"] if r["id"] == str(incident))
    assert [r["evidence_id"] for r in row["history"]] == [None, proof["evidence_id"], None]


def test_effective_facts_use_current_context_and_session_opening_cohort(flow, case, identity):
    api, original, first, path = flow
    _, support = grant(case, identity, "SUPPORT")

    def ops(**params):
        return ok(
            api.get(ADMIN + "/agentops", headers=support, params=window(release=case.release, **params))
        )

    resume = {
        "assessment_id": original["assessment_id"],
        "resume_session_id": first["session_id"],
        "idempotency_key": str(uuid4()),
    }
    ok(api.post(START, json=resume))
    ok(api.post(START, json=resume))
    valid(api.post(ANSWER, json=submit(first, answer="UNKNOWN")))
    before = ops()
    assert before["resumed"] == before["answers_unknown"] == before["confirmed"] == 1
    confirm(api, path, propose(api, path, 1, "SENT"))
    after = ops()
    assert after["answers_unknown"] == 0 and after["confirmed"] == 1
    confirm(api, path, propose(api, path, 2, "URGENT"))
    confirm(api, path, propose(api, path, 3, "CALM"))
    assert ops()["confirmed"] == 2
    confirm(api, path, propose(api, path, 4, "SENT", retract=True))
    edited = ops()
    assert edited["confirmed"] == edited["edits"] == edited["withdrawals"] == 1
    assert edited["deleted_sessions"] == 0
    with case.db.owner.connect() as db:
        opened = db.execute(
            "SELECT opened_at FROM app.verification_session WHERE id=%s", (first["session_id"],)
        ).fetchone()[0]
    # A session which started outside the creation interval belongs to the opening interval.
    cohort = ops(**{"from": opened.isoformat()})
    assert cohort["opened"] == cohort["resumed"] == 1 and cohort["n"] == 0
    previous = ops(**{"to": opened.isoformat()})
    assert previous["n"] == 1 and previous["opened"] == previous["confirmed"] == 0


@pytest.mark.parametrize("first_delivery", ["two_tabs", "resume", "revoke"])
def test_context_confirmation_claims_one_reply_across_reads_and_purge(
    admin, case, identity, first_delivery
):
    """A P0 receipt is not advice. Count its first delivered reply once, never a reread."""
    from concurrent.futures import ThreadPoolExecutor

    from tests.integration.test_knowledge import REVOKE, package, revoke
    from tests.integration.test_verification import DELETE

    doc = package(admin.source)
    doc["questions"] = doc["questions"][:1]
    bank = prepared(admin, doc)
    post(admin, PUBLISH, publish(bank, version(admin)))
    _, support = grant(case, identity, "SUPPORT")
    api = admin.api

    start = datetime.now(UTC).isoformat()

    def ops(**params):
        # The reporting window is half-open. A fast request can start and finish
        # on one Windows clock tick. Include that tick at datetime precision.
        end = (datetime.now(UTC) + timedelta(microseconds=1)).isoformat()
        query = window(**{"from": start, "to": end, "release": bank["id"], **params})
        return ok(api.get(ADMIN + "/agentops", headers=support, params=query))

    original, session = begin(api)
    aid, sid = original["assessment_id"], session["session_id"]
    url = READ + aid
    path = url + "/sessions/" + sid + "/context"
    confirm(api, path, propose(api, path, 0, "URGENT"))
    before = ops()
    assert before["advice"] == before["lookup"] == []
    assert before["rereads"] == 0
    if first_delivery == "two_tabs":
        with case.client() as other, ThreadPoolExecutor(2) as pool:
            jobs = [pool.submit(tab.get, url) for tab in (api, other)]
            one, two = [ok(job.result())["session"] for job in jobs]
    elif first_delivery == "resume":
        body = dict(assessment_id=aid, resume_session_id=sid, idempotency_key=str(uuid4()))
        one = valid(api.post(START, json=body))
        two = valid(api.post(START, json=body))
    else:
        post(admin, REVOKE, revoke(bank, version(admin)), "RevokeReceipt")
        one, two = [ok(api.get(url))["session"] for _ in range(2)]
        assert one["citations"] == [] and one["stop_reason"] == "SOURCE_UNAVAILABLE"
    assert one == two
    mode, lookup = ("GENERAL", "REVOKED") if first_delivery == "revoke" else ("TEMPLATE", "MATCH")
    assert (one["advice_mode"], one["lookup"]) == (mode, lookup)
    snapshot = ops()
    assert snapshot["advice"] == [{"code": mode, "n": 1}]
    assert snapshot["lookup"] == [{"code": lookup, "n": 1}]
    assert snapshot["rereads"] == snapshot["enabled_lookups"] == 1
    assert snapshot["sent"] == snapshot["reserved"] == 0
    assert snapshot["template_rate"] == snapshot["match_rate"] == int(mode == "TEMPLATE")
    cutoff = datetime.now(UTC).isoformat()
    assert ok(api.get(url))["session"] == one
    later = ops(**{"from": cutoff})
    assert later["advice"] == later["lookup"] == []
    assert later["rereads"] == 1 and later["template_rate"] is None
    with case.db.owner.connect() as db:
        (claim,) = db.execute(
            """SELECT c.attempt_id FROM app.ops_context_reply c
                 JOIN app.context_event e ON e.event_id=c.event_id WHERE e.session_id=%s""",
            (sid,),
        ).fetchall()
    response = api.delete(DELETE + sid, headers={"Idempotency-Key": str(uuid4())})
    assert response.status_code == 204
    after = ops()
    assert after["rereads"] == 2 and after["deleted_sessions"] == 1
    assert after["advice"] == snapshot["advice"] and after["lookup"] == snapshot["lookup"]
    with case.db.owner.connect() as db:
        assert db.execute(
            "SELECT count(*),count(event_id) FROM app.ops_context_reply WHERE attempt_id=%s", claim
        ).fetchone() == (1, 0)
        assert not db.execute("SELECT 1 FROM app.trace_reference WHERE session_id=%s", (sid,)).fetchone()


def test_proposal_cohort_expiry_replacement_and_missing_receipt(flow, case, identity):
    api, original, first, path = flow
    _, support = grant(case, identity, "SUPPORT")

    def ops(**params):
        return ok(
            api.get(ADMIN + "/agentops", headers=support, params=window(release=case.release, **params))
        )

    empty = ops()["context"]
    assert empty["proposed"] == empty["writes"] == 0
    assert empty["acceptance"] is empty["expiry_rate"] is empty["failure_rate"] is None
    stale = propose(api, path, 0, "SENT")
    current = propose(api, path, 0, "URGENT")
    pending = ops()["context"]
    assert pending["proposed"] == 2 and pending["pending"] == pending["invalidated"] == 1
    assert pending["acceptance"] == pending["expiry_rate"] == 0
    error(api.post(path + "/confirm", json=stale), 409)
    cutoff = datetime.now(UTC).isoformat()
    confirm(api, path, current)
    # Outcome follows the preview. The save command belongs to the next interval.
    previous = ops(**{"to": cutoff})["context"]
    assert previous["accepted"] == previous["invalidated"] == previous["writes"] == 1
    assert previous["write_rejected"] == 1 and previous["failure_rate"] == 0
    next_window = ops(**{"from": cutoff})["context"]
    assert next_window["proposed"] == 0
    assert next_window["writes"] == next_window["committed"] == 1
    expired = propose(api, path, 1, "CALM")
    with case.db.owner.connect() as db:
        db.execute(
            "UPDATE app.context_proposal SET expires_at=now() WHERE session_id=%s",
            (first["session_id"],),
        )
    assert ops()["context"]["expired"] == 1
    error(api.post(path + "/confirm", json=expired), 409)
    confirm(api, path, propose(api, path, 1, "CALM"))
    confirm(api, path, propose(api, path, 2, "CALM", retract=True))
    measured = ops()["context"]
    assert measured == dict(
        proposed=5,
        accepted=3,
        pending=0,
        expired=1,
        invalidated=1,
        missing=0,
        acceptance=1,
        expiry_rate=0.2,
        writes=5,
        write_failures=0,
        write_rejected=2,
        failure_rate=0,
        committed=3,
        edit_rate=pytest.approx(1 / 3),
        withdrawal_rate=pytest.approx(1 / 3),
    )
    # Simulate a lost counter after the product transaction. Never infer an expiry.
    with case.db.owner.connect() as db:
        db.execute(
            """DELETE FROM app.ops_proposal_close WHERE disposition='EXPIRED'
                       AND attempt_id IN (SELECT attempt_id FROM app.trace_event
                        WHERE root_trace_id=%s AND stage='context_proposed')""",
            (original["trace_id"],),
        )
    missing = ops()
    assert missing["partial"] and missing["context"]["missing"] == 1
    assert missing["context"]["expired"] == 0 and missing["context"]["accepted"] == 3

    from datetime import timedelta

    from sqlalchemy import text

    from phisinglenai.observability.worker import collect
    from phisinglenai.persistence.grants import grant_observer

    # A blind spot inhibits a healthy window without forcing all later cycles partial.
    with case.db.owner.engine.connect() as conn:
        role = "watch_" + uuid4().hex
        conn.exec_driver_sql("CREATE ROLE " + role)
        grant_observer(conn.connection.driver_connection, role)
        conn.exec_driver_sql("SET LOCAL ROLE " + role)
        now = datetime.now(UTC) + timedelta(minutes=1)
        read = text("SELECT partial FROM app.ops_heartbeat WHERE env='test'")
        signals = collect(conn, "test", now=now)
        assert conn.scalar(read) is True
        assert not any(s.firing is False for s in signals)
        assert collect(conn, "test", now=now + timedelta(minutes=17))
        assert conn.scalar(read) is False
        conn.rollback()


def test_failed_context_save_is_not_a_commit_or_a_replay(flow, case, identity, monkeypatch):
    import psycopg

    from phisinglenai.orchestrator import context

    api, _, _, path = flow
    _, support = grant(case, identity, "SUPPORT")
    preview = propose(api, path, 0, "URGENT")

    def unavailable(*args, **kwargs):
        raise psycopg.OperationalError()

    with monkeypatch.context() as patch:
        patch.setattr(context, "apply", unavailable)
        error(api.post(path + "/confirm", json=preview), 503)
    confirm(api, path, preview)
    data = ok(api.get(ADMIN + "/agentops", headers=support, params=window(release=case.release)))
    stats = data["context"]
    assert stats["writes"] == 2 and stats["write_failures"] == stats["committed"] == 1
    assert stats["failure_rate"] == 0.5 and stats["write_rejected"] == 0
    assert stats["proposed"] == stats["accepted"] == 1
    assert data["sent"] == data["reserved"] == 0
