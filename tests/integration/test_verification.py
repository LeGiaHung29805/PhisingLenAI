"""M7 through the production ASGI boundary, restricted SQL user and disposable PostgreSQL."""
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from uuid import uuid4

import psycopg
from psycopg import sql
import pytest

from phisinglenai.persistence.grants import grant_cleanup, grant_runtime
from phisinglenai.verification import cleanup

from tests.api.test_integration_contract import schema_for
from tests.integration.test_orchestrator import (
    ANALYZE, BASE, HTML, READ, case, error, identity, ok, request,
)

START = BASE + "/verify/start"
ANSWER = BASE + "/verify/answer"
DELETE = BASE + "/verify/sessions/"
PREFS = BASE + "/preferences"


def key():
    return str(uuid4())


def valid(response, schema="Session", status=200):
    assert response.status_code == status, response.text
    assert response.headers["cache-control"] == "no-store"
    data = response.json()
    schema_for(schema).validate(data)
    if schema == "Session":
        assert data["p2_shadow"] is None
    return data


def submit(session, **changes):
    return dict(dict(session_id=session["session_id"], session_version=session["session_version"],
                     question_id=session["pending_question_id"], idempotency_key=key()), **changes)


@pytest.fixture
def flow(case):
    case.stub.score = .58
    with case.db.owner.connect() as db:
        db.execute("""UPDATE app.question SET weight=.12,separate_event=true,priority=2,
                   prompt='Tin nhắn riêng có thúc ép bạn không?' WHERE release_id=%s""", (case.release,))
        for code, weight, priority in [("03", ".18", 1), ("02", ".10", 3), ("06", ".15", 4)]:
            db.execute("""INSERT INTO app.question VALUES (%s,%s,%s,%s,'why',%s,true,%s)""",
                       (case.release, "q"+code, "CTX_R"+code, "prompt"+code, weight, priority))
        for code, slot in [("URGENT", 1), ("CALM", 1), ("PAGE", 1), ("OTHER", 1), ("SENT", 2)]:
            db.execute("INSERT INTO app.context_code VALUES (%s,'CHAT',%s,%s,'example')",
                       (case.release, code, slot))
            if code != "OTHER":
                db.execute("""INSERT INTO app.context_mapping VALUES
                           (%s,'CHAT','A',%s,%s,%s,%s,%s)""",
                           (case.release, slot, code, "CTX_R03" if code == "SENT" else "CTX_R01",
                            "NO" if code == "CALM" else "YES", code != "PAGE"))
    with case.client() as client:
        original = ok(client.post(ANALYZE, json=request(html=HTML)))
        aid = original["assessment_id"]
        initial = valid(client.post(START, json=dict(assessment_id=aid, idempotency_key=key())))
        path = READ + aid + "/sessions/" + initial["session_id"] + "/context"
        yield client, original, initial, path


def inspect_session(case, s):
    with case.db.owner.connect() as db:
        return db.execute("""SELECT revision,turn_count,p2_shadow,state
                           FROM app.verification_session WHERE id=%s""", (s["session_id"],)).fetchone()


def test_reload_edit_skip_and_lost_response(flow, case):
    client, original, first, path = flow
    aid, sid = original["assessment_id"], first["session_id"]
    assert first["pending_question_id"] == "q03" and first["remaining_turns"] == 2
    assert inspect_session(case, first) == (0, 1, None, "ACTIVE")
    assert valid(client.post(START, json=dict(assessment_id=aid, idempotency_key=key(),
                                             resume_session_id=sid))) == first
    body = submit(first, answer="YES")
    second = valid(client.post(ANSWER, json=body))
    assert second["pending_question_id"] == "q" and second["why"] == "why"
    assert valid(client.post(ANSWER, json=body)) == second
    error(client.post(ANSWER, json=dict(body, answer="NO")), 409)
    error(client.post(ANSWER, json=submit(first, answer="NO")), 409)
    assert inspect_session(case, second) == (1, 2, Decimal(".76"), "ACTIVE")
    third = valid(client.post(ANSWER, json=submit(second, answer="YES")))
    assert inspect_session(case, third) == (2, 3, Decimal(".88"), "ACTIVE")
    with case.db.owner.connect() as db:
        db.execute("INSERT INTO app.advice VALUES (%s,2,%s,NULL,'obsolete','[]')", (aid, case.release))
    for i, previous in enumerate((second, first), 3):
        change = submit(third, answer="NO", question_id=previous["pending_question_id"],
                        replaces_turn_id=previous["turn_id"])
        error(client.post(ANSWER, json=dict(change, replaces_turn_id=key())), 409)
        edited = valid(client.post(ANSWER, json=change))
        assert edited["turn_id"] == third["turn_id"] and edited["remaining_turns"] == 0
        assert edited["session_version"] == i
        third = edited
    assert inspect_session(case, third) == (4, 3, Decimal(".58"), "ACTIVE")
    assert len(third["answers"]) == 2 and all(a["answer"] == "NO" for a in third["answers"])
    assert valid(client.post(ANSWER, json=body)) == third
    result = ok(client.get(READ + aid))
    assert result.pop("session") == third and result == original
    assert valid(client.get(path), "ContextSnapshot")["revision"] == 4
    final = valid(client.post(ANSWER, json=submit(third, skip=True)))
    assert final["stop_reason"] == "SKIPPED" and final["advice"] and not final["turn_id"]
    error(client.post(ANSWER, json=dict(change, session_version=5, idempotency_key=key())), 409)
    with case.db.owner.connect() as db:
        assert db.execute("SELECT count(*) FROM app.answer_revision WHERE session_id=%s",
                          (sid,)).fetchone() == (4,)
        for table in ("advice", "llm_reservation"):
            assert not db.execute(f"SELECT 1 FROM app.{table} WHERE assessment_id=%s", (aid,)).fetchone()
    assert case.stub.calls == ["B3"]


def propose(client, path, rev, code, **options):
    body = dict(dict(revision=rev, topic="CHAT", object_key="A", code=code, idempotency_key=key()),
                **options)
    preview = valid(client.post(path+"/proposals", json=body), "ProposalReceipt", 201)
    assert valid(client.post(path+"/proposals", json=body), "ProposalReceipt", 201) == preview
    return dict(revision=rev, proposal_id=preview["proposal_id"], request_id=key())


def confirm(client, path, body):
    result = valid(client.post(path+"/confirm", json=body), "ContextReceipt")
    assert result == dict(revision=body["revision"]+1, replayed=False)
    assert valid(client.post(path+"/confirm", json=body), "ContextReceipt") == dict(result, replayed=True)


def test_mapping_new_event_replacement_and_withdrawal(flow, case):
    client, original, first, path = flow
    second = valid(client.post(ANSWER, json=submit(first, answer="YES")))
    preview = propose(client, path, 1, "SENT")
    assert valid(client.get(path), "ContextSnapshot")["facts"] == []
    confirm(client, path, preview)
    assert inspect_session(case, first)[:3] == (2, 2, Decimal(".76"))
    error(client.post(ANSWER, json=submit(second, answer="NO")), 409)
    for rev, code, expected in [(2, "PAGE", ".76"), (3, "URGENT", ".88"), (4, "CALM", ".76"),
                                (5, "OTHER", ".76"), (6, "URGENT", ".88")]:
        confirm(client, path, propose(client, path, rev, code))
        assert inspect_session(case, first)[:3] == (rev+1, 3, Decimal(expected))
    confirm(client, path, propose(client, path, 7, "URGENT", retract=True))
    assert inspect_session(case, first)[:3] == (8, 3, Decimal(".76"))
    confirm(client, path, propose(client, path, 8, "SENT", retract=True))
    assert inspect_session(case, first)[:3] == (9, 3, None)
    result = ok(client.get(READ + original["assessment_id"]))
    current = result.pop("session")
    assert current["pending_question_id"] == "q02" and result == original
    assert current["answers"] == [] and "fact" not in current and "guidance" not in current
    error(client.post(ANSWER, json=submit(current, question_id="q03", answer="YES",
                                          replaces_turn_id=first["turn_id"])), 409)


@pytest.mark.parametrize("score,limit", [(.3499, 1), (.35, 3), (.6499, 3), (.65, 2), (.8499, 2), (.85, 0)])
def test_route_limit_enforced(flow, case, score, limit):
    client, _, _, _ = flow
    case.stub.score = score
    original = ok(client.post(ANALYZE, json=request()))
    body = dict(assessment_id=original["assessment_id"], idempotency_key=key())
    if score < .35:
        error(client.post(START, json=body), 422)
        body["deep_check"] = True
        error(client.post(START, json=body), 422)
        assert "session" not in ok(client.get(READ + original["assessment_id"]))
        return
    current = valid(client.post(START, json=body))
    assert valid(client.post(START, json=body)) == current
    asked = []
    for i in range(limit):
        asked.append(current["pending_question_id"])
        assert current["remaining_turns"] == limit-i-1
        current = valid(client.post(ANSWER, json=submit(current, answer="UNKNOWN")))
    assert len(set(asked)) == limit
    assert current["stop_reason"] == ("TURN_LIMIT" if limit else "EXPLAIN_ONLY")
    assert current["advice"] and current["pending_question_id"] is current["turn_id"] is None
    assert inspect_session(case, current)[2] == (Decimal(str(score)) if limit else None)
    error(client.post(ANSWER, json=submit(current, question_id="q", answer="YES")), 409)
    assert valid(client.post(START, json=body)) == current


def test_active_user_only_and_live_sources(flow, case):
    client, original, first, path = flow
    sid = first["session_id"]
    aid = original["assessment_id"]
    bad = dict(assessment_id=aid, resume_session_id=key(), idempotency_key=key())
    error(client.post(START, json=bad), 404)
    error(client.get(path, headers={"authorization": "Bearer secret-marker"}), 401)
    for route, method, body in [
        (START, "POST", dict(assessment_id=aid, idempotency_key=key())),
        (ANSWER, "POST", submit(first, answer="NO")),
        (path, "GET", None), (path, "DELETE", {"revision": 0}),
        (DELETE + sid, "DELETE", None),
    ]:
        headers = {**case.other, "Idempotency-Key": key()}
        error(client.request(method, route, headers=headers, json=body), 404)
    error(client.get(path.replace(aid, key())), 404)
    error(client.delete(DELETE + sid), 422)
    error(client.post(ANSWER, json=submit(first, question_id="q", answer="YES")), 409)
    preview = propose(client, path, 0, "SENT")
    with case.db.owner.connect() as db:
        db.execute("UPDATE app.knowledge_release SET state='REVOKED' WHERE id=%s", (case.release,))
    error(client.post(path+"/confirm", json=preview), 409)
    error(client.post(ANSWER, json=submit(first, answer="YES")), 409)
    result = ok(client.get(READ + aid))
    unavailable = result.pop("session")
    assert result == original and unavailable["stop_reason"] == "SOURCE_UNAVAILABLE"
    assert unavailable["next_question"] is None and "answers" not in unavailable
    assert inspect_session(case, first) == (0, 1, None, "ACTIVE")
    headers = {"Idempotency-Key": key()}
    for _ in range(2):
        response = client.delete(DELETE + sid, headers=headers)
        assert response.status_code == 204 and response.content == b""
    assert ok(client.get(READ + aid)) == dict(original, verification_closed=True)


@pytest.mark.parametrize("invalid", [
    {}, {"skip": False}, {"skip": 1}, {"skip": True, "answer": "YES"},
    {"skip": True, "replaces_turn_id": key()}, {"answer": None}, {"answer": "secret-marker"},
    {"answer": "YES", "new_event": True}, {"answer": "NO", "session_version": True},
    {"answer": "YES", "p2_shadow": .99}, {"answer": "NO", "owner_id": key()},
    {"answer": "YES", "idempotency_key": " "}, {"answer": "YES", "replaces_turn_id": None},
])
def test_invalid_input_fails_closed(flow, case, invalid):
    client, original, first, path = flow
    error(client.post(ANSWER, json=submit(first, **invalid)), 422)
    assert inspect_session(case, first) == (0, 1, None, "ACTIVE")


def test_two_tabs_start_and_mixed_writes(flow, case):
    client, _, _, _ = flow
    original = ok(client.post(ANALYZE, json=request()))
    aid = original["assessment_id"]
    with case.client() as other, ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(c.post, START, json=dict(assessment_id=aid, idempotency_key=key()))
                for c in (client, other)]
        first, resumed = [valid(job.result()) for job in jobs]
        assert first == resumed
        path = READ + aid + "/sessions/" + first["session_id"] + "/context"
        preview = propose(client, path, 0, "SENT")
        jobs = [pool.submit(client.post, path+"/confirm", json=preview),
                pool.submit(other.post, ANSWER, json=submit(first, answer="NO"))]
        results = [job.result() for job in jobs]
        assert sorted(r.status_code for r in results) == [200, 409]
        result = ok(client.get(READ + aid))
        current = result.pop("session")
        assert result == original and current["session_version"] == 1
        assert current["pending_question_id"] == "q"
        body = submit(current, answer="UNKNOWN")
        jobs = [pool.submit(c.post, ANSWER, json=body) for c in (client, other)]
        a, b = [valid(job.result()) for job in jobs]
        assert a == b and a["session_version"] == 2
        assert inspect_session(case, a)[:2] == (2, 3)


def test_preview_expiration_replacement_and_immutable_confirmation(flow, case):
    client, original, first, path = flow
    body = dict(revision=0, topic="CHAT", code="SENT", object_key="A", idempotency_key=key())
    for invalid in (dict(text="secret-marker"), dict(code="UNLISTED"), dict(weight=.99)):
        error(client.post(path+"/proposals", json=dict(body, **invalid)), 422)
    valid(client.post(path+"/proposals", json=body), "ProposalReceipt", 201)
    error(client.post(path+"/proposals", json=dict(body, code="CALM")), 409)
    expired = propose(client, path, 0, "URGENT")
    error(client.post(path+"/proposals", json=body), 409)
    with case.db.owner.connect() as db:
        assert db.execute("""UPDATE app.context_proposal SET expires_at=now()
                           WHERE proposal_id=%s AND expires_at<=now()+interval '10 minutes'
                           RETURNING 1""", (expired["proposal_id"],)).fetchone()
    error(client.post(path+"/confirm", json=expired), 409)
    current = propose(client, path, 0, "SENT", object_key="B")
    confirm(client, path, current)
    error(client.post(path+"/confirm", json=dict(current, proposal_id=key())), 409)
    assert inspect_session(case, first) == (1, 1, None, "ACTIVE")
    assert valid(client.get(path), "ContextSnapshot")["facts"][0]["object_key"] == "B"


def test_preferences_cas_and_consent_isolation(case):
    with case.client() as client:
        initial = valid(client.get(PREFS), "Preferences")
        assert initial == dict(invite_verify=True, allow_explain=False, concise=False,
                               contribute_context=False, remember_presentation=False, revision=0)
        body = dict(expected_revision=0, idempotency_key=key())
        for invalid in ({}, {"allow_explain": None}, {"concise": "yes"}, {"invite_verify": 0}):
            error(client.patch(PREFS, json=dict(body, **invalid)), 422)
        change = dict(body, remember_presentation=True, concise=True, allow_explain=True)
        changed = valid(client.patch(PREFS, json=change), "Preferences")
        assert changed["revision"] == 1 and changed["concise"] and not changed["contribute_context"]
        assert valid(client.patch(PREFS, json=change), "Preferences") == changed
        error(client.patch(PREFS, json=dict(change, allow_explain=False)), 409)
        error(client.patch(PREFS, json=dict(change, idempotency_key=key())), 409)
        off = valid(client.patch(PREFS, json=dict(expected_revision=1, idempotency_key=key(),
                                                  allow_explain=False, remember_presentation=False,
                                                  contribute_context=True)), "Preferences")
        assert off == dict(initial, revision=2, contribute_context=True, concise=True)
        manual = valid(client.patch(PREFS, json=dict(expected_revision=2, idempotency_key=key(),
                                                     concise=False)), "Preferences")
        assert manual == dict(initial, revision=3, contribute_context=True)
        assert valid(client.get(PREFS, headers=case.other), "Preferences") == initial


def seed_reservation(db, aid):
    db.execute("""INSERT INTO app.llm_reservation
               (assessment_id,owner_hash,status,prompt_version,model_version,sent_count,sent_at)
               VALUES (%s,repeat('c',64),'SENT','v1','test',1,now())""", (aid,))


def test_deletion_replay_tombstones_and_budget(flow, case):
    client, original, first, path = flow
    aid, sid = original["assessment_id"], first["session_id"]
    body = submit(first, answer="YES")
    valid(client.post(ANSWER, json=body))
    with case.db.owner.connect() as db:
        seed_reservation(db, aid)
    preview = propose(client, path, 1, "URGENT")
    confirm(client, path, preview)
    propose(client, path, 2, "CALM")
    headers = {"Idempotency-Key": key()}
    error(client.request("DELETE", path, json={"revision": 1}, headers=headers), 409)
    for retry in (False, True):
        result = valid(client.request("DELETE", path, json={"revision": 2}, headers=headers),
                       "ContextReceipt")
        assert result == dict(revision=3, replayed=retry)
    error(client.post(START, json=dict(assessment_id=aid, idempotency_key=key())), 410)
    error(client.post(ANSWER, json=body), 410)
    error(client.post(path+"/confirm", json=preview), 410)
    error(client.get(path), 410)
    assert ok(client.get(READ+aid)) == dict(original, verification_closed=True)
    with case.db.owner.connect() as db:
        for table in ("answer_revision", "context_event", "context_head", "context_receipt",
                      "context_proposal"):
            assert not db.execute(f"SELECT 1 FROM app.{table} WHERE session_id=%s", (sid,)).fetchone()
        assert db.execute("SELECT p2_shadow,pending_turn_id,shown FROM app.verification_session WHERE id=%s",
                          (sid,)).fetchone() == (None, None, [])
        assert db.execute("""SELECT count(*) FROM app.idempotency WHERE owner_id=%s AND status='DELETED'
                           AND resource_id IS NULL AND proposal_id IS NULL""", (case.owner,)).fetchone() == (4,)
        assert db.execute("SELECT status,sent_count FROM app.llm_reservation WHERE assessment_id=%s",
                          (aid,)).fetchone() == ("SENT", 1)
    with case.db.runtime.connect() as db, pytest.raises(psycopg.errors.InsufficientPrivilege), db.transaction():
        db.execute("DELETE FROM app.context_outbox WHERE session_id=%s", (sid,))


def test_ttl_and_reconcile_with_restricted_worker(flow, case):
    client, original, first, path = flow
    sid = first["session_id"]
    valid(client.post(ANSWER, json=submit(first, answer="YES")))
    propose(client, path, 1, "URGENT")
    with case.db.owner.connect() as db:
        db.execute("UPDATE app.context_proposal SET expires_at=now() WHERE session_id=%s", (sid,))
        assert cleanup.expire(db, 100)[1] == 1
        db.execute("UPDATE app.verification_session SET expires_at=now() WHERE id=%s", (sid,))
    assert ok(client.get(READ + original["assessment_id"]))["session"]["state"] == "EXPIRED"
    error(client.post(ANSWER, json=submit(first, answer="NO")), 410)
    with case.db.owner.connect() as db, db.transaction(force_rollback=True):
        role = "cleanup_" + uuid4().hex
        db.execute(sql.SQL("CREATE ROLE {} NOLOGIN").format(sql.Identifier(role)))
        grant_cleanup(db, role)
        with pytest.raises(ValueError, match="different API and cleanup roles"):
            grant_runtime(db, role)
        with case.db.runtime.connect() as api:
            with pytest.raises(ValueError, match="different API and cleanup roles"):
                grant_cleanup(db, api.info.user)
        db.execute(sql.SQL("SET LOCAL ROLE {}").format(sql.Identifier(role)))
        with pytest.raises(psycopg.errors.InsufficientPrivilege), db.transaction():
            db.execute("SELECT * FROM app.answer_revision")
        stats = cleanup.sweep(db, 1000)
        assert stats["sessions"] == 1 and stats["failed"] == stats["pending"] == 0
        assert not any(cleanup.sweep(db).values())
        assert db.execute("SELECT purged FROM app.context_watermark WHERE session_id=%s",
                          (sid,)).fetchone() == (True,)
        db.execute("RESET ROLE")
        assert not db.execute("SELECT 1 FROM app.answer_revision WHERE session_id=%s", (sid,)).fetchone()
        # Simulate a pre-M7 expired row without an independent PURGE.
        db.execute("DELETE FROM app.context_outbox WHERE session_id=%s", (sid,))
        assert cleanup.expire(db, 100)[0] == 1
        assert cleanup.deliver(db) == "stale"
    with case.db.owner.connect() as db:
        cleanup.sweep(db, 1000)


@pytest.mark.parametrize("explicit", [False, True])
def test_atomic_purge_survives_cascade_and_crash(flow, case, explicit, monkeypatch):
    client, original, first, path = flow
    aid, sid = original["assessment_id"], first["session_id"]
    with case.db.owner.connect() as db:
        cleanup.sweep(db, 1000)
        seed_reservation(db, aid)
    confirm(client, path, propose(client, path, 0, "SENT"))
    if explicit:
        assert client.delete(DELETE+sid, headers={"Idempotency-Key": key()}).status_code == 204
    with case.db.owner.connect() as db:
        with db.transaction(force_rollback=True):
            db.execute("DELETE FROM app.assessment WHERE id=%s", (aid,))
        assert db.execute("SELECT 1 FROM app.verification_session WHERE id=%s", (sid,)).fetchone()
        db.execute("DELETE FROM app.assessment WHERE id=%s", (aid,))
        assert not db.execute("SELECT 1 FROM app.verification_session WHERE id=%s", (sid,)).fetchone()
        queue = db.execute("""SELECT event_id FROM app.context_outbox
                            WHERE session_id=%s AND kind='PURGE'""", (sid,)).fetchall()
        assert len(queue) == 1
        assert db.execute("SELECT sent_count FROM app.llm_reservation WHERE assessment_id=%s",
                          (aid,)).fetchone() == (1,)
    # The process dies after applying an effect but before committing its ACK.
    apply = cleanup._apply

    def crash(cur, event):
        assert event["event_id"] == queue[0][0]
        apply(cur, event)
        raise SystemExit()

    with monkeypatch.context() as patch:
        patch.setattr(cleanup, "_apply", crash)
        with pytest.raises(SystemExit), case.db.owner.connect() as db:
            cleanup.deliver(db)
    with case.db.owner.connect() as db:
        assert not db.execute("SELECT 1 FROM app.context_watermark WHERE session_id=%s", (sid,)).fetchone()
        assert cleanup.deliver(db) == "applied"
        assert cleanup.deliver(db) == "stale"
        db.execute("UPDATE app.context_outbox SET delivered_at=NULL WHERE session_id=%s", (sid,))
        assert cleanup.sweep(db)["stale"] == 2
        assert db.execute("SELECT event_id,purged FROM app.context_watermark WHERE session_id=%s",
                          (sid,)).fetchone() == (queue[0][0], True)


def test_bounded_retry_and_parallel_consumers(flow, case, monkeypatch):
    client, original, first, path = flow
    with case.db.owner.connect() as db:
        cleanup.sweep(db, 1000)
    confirm(client, path, propose(client, path, 0, "URGENT"))

    def transient(cur, event):
        raise OSError("secret-marker")

    with monkeypatch.context() as patch, case.db.owner.connect() as db:
        patch.setattr(cleanup, "_apply", transient)
        for _ in range(5):
            assert cleanup.deliver(db) == "failed"
            assert cleanup.deliver(db) is None
            db.execute("UPDATE app.context_outbox SET available_at=now() WHERE session_id=%s",
                       (first["session_id"],))
        assert cleanup.sweep(db)["blocked"] == 1
        db.execute("UPDATE app.context_outbox SET attempts=0 WHERE session_id=%s", (first["session_id"],))

    def consume():
        with case.db.owner.connect() as db:
            return cleanup.deliver(db)

    with ThreadPoolExecutor(2) as pool:
        assert {job.result() for job in [pool.submit(consume), pool.submit(consume)]} == {"applied", None}


def test_live_code_source_and_question_pin_are_rechecked(flow, case):
    client, original, first, path = flow
    aid = original["assessment_id"]
    confirm(client, path, propose(client, path, 0, "URGENT"))
    with case.db.owner.connect() as db:
        db.execute("""INSERT INTO app.knowledge_item VALUES
                   (%s,'valid','https://synthetic.example/item',repeat('c',64),now(),now()+interval '1 day','guide',NULL)""",
                   (case.release,))
        db.execute("UPDATE app.knowledge_item SET revoked_at=now() WHERE release_id=%s AND id='example'",
                   (case.release,))
    error(client.get(path), 422)
    error(client.post(ANSWER, json=submit(first, session_version=1, answer="YES")), 422)
    assert inspect_session(case, first)[:2] == (1, 1)
    result = ok(client.get(READ+aid))
    assert result.pop("session")["stop_reason"] == "SOURCE_UNAVAILABLE" and result == original
    with case.db.owner.connect() as db:
        db.execute("UPDATE app.knowledge_release SET question_version='other' WHERE id=%s", (case.release,))
    error(client.post(START, json=dict(assessment_id=aid, idempotency_key=key())), 409)
    assert client.delete(DELETE+first["session_id"], headers={"Idempotency-Key": key()}).status_code == 204


def test_no_implicit_questions_or_external_calls(case):
    with case.client() as client:
        valid(client.patch(PREFS, json=dict(idempotency_key=key(), expected_revision=0,
                                            invite_verify=False, allow_explain=True)), "Preferences")
        result = ok(client.post(ANALYZE, json=request(include_explanation=True)))
        assert "session" not in result and result["p1"]["score"] == .51
        aid = result["assessment_id"]
        with case.db.owner.connect() as db:
            assert not db.execute("SELECT 1 FROM app.verification_session WHERE assessment_id=%s",
                                  (aid,)).fetchone()
            seed_reservation(db, aid)
            db.execute("UPDATE app.llm_reservation SET status='TIMEOUT' WHERE assessment_id=%s", (aid,))
        session = valid(client.post(START, json=dict(assessment_id=aid, idempotency_key=key())))
        final = valid(client.post(ANSWER, json=submit(session, answer="YES")))
        assert final["state"] == "COMPLETED" and final["advice"]
        assert inspect_session(case, session)[2] == Decimal(".51")
        assert ok(client.get(READ+aid)) == dict(result, session=final)
        with case.db.owner.connect() as db:
            assert db.execute("SELECT status,sent_count,cost FROM app.llm_reservation WHERE assessment_id=%s",
                              (aid,)).fetchone() == ("TIMEOUT", 1, None)


def test_trace_privacy_root_and_quota(flow, case, capsys):
    client, original, first, path = flow
    supplied = key()
    body = submit(first, answer="UNKNOWN", idempotency_key="secret-marker")
    response = client.post(ANSWER, json=body, headers={"X-Trace-Id": supplied})
    valid(response)
    assert response.headers["x-trace-id"] != supplied
    with case.db.owner.connect() as db:
        rows = db.execute("""
            SELECT root_trace_id::text,data_redacted FROM app.trace_event
            WHERE trace_id=%s ORDER BY seq
        """, (response.headers["x-trace-id"],)).fetchall()
        assert rows[-1][0] == original["trace_id"]
        assert all(row["operation"] == "verify_answer" for _, row in rows)
        assert not db.execute("SELECT 1 FROM app.idempotency WHERE key='secret-marker'").fetchone()
    logs = capsys.readouterr().out
    for secret in ("secret-marker", "UNKNOWN", first["turn_id"], first["session_id"], "Bearer "):
        assert secret not in logs and secret not in str(rows)
    with case.client(requests_per_minute=1) as limited:
        error(limited.get(path), 429)
    with case.db.owner.connect() as db:
        db.execute("UPDATE app.principal SET state='DISABLED' WHERE id=%s", (case.owner,))
    error(client.get(path), 403)
    error(client.post(ANSWER, json=body), 403)


def test_mira_option_is_scoped_and_survives_replay_reload_and_edit(flow, case):
    client, original, first, _ = flow
    assert len(first["options"]) == 5
    choice = submit(first, answer="YES", option_code="CTX_R03_READ")
    for change in (dict(option_code="CTX_R01_RUSH"), dict(answer="NO"), dict(option_code="CTX_R03_FAKE")):
        error(client.post(ANSWER, json={**choice, **change}), 422)
    error(client.post(ANSWER, json=submit(first, skip=True, option_code="CTX_R03_READ")), 422)
    second = valid(client.post(ANSWER, json=choice))
    assert valid(client.post(ANSWER, json=choice)) == second
    error(client.post(ANSWER, json=dict(choice, option_code="CTX_R03_SEND")), 409)
    previous = second["answers"][0]
    assert second["guidance"]["level"] == "HIGH" and second["guidance"]["raised"]
    assert "mã xác thực" in second["guidance"]["reasons"][0]
    assert ok(client.get(READ + original["assessment_id"]))["session"]["guidance"] == second["guidance"]
    assert previous["option_code"] == "CTX_R03_READ" and previous["options"] == first["options"]
    assert second["options"][0]["code"] == "CTX_R01_THREAT"
    assert "đọc mã" in second["options"][0]["example"]
    assert "người gọi" in second["safety"]["now"]
    assert second["guidance"]["actions"][0] == second["safety"]["now"]
    edited = valid(client.post(ANSWER, json=submit(
        second, question_id=previous["question_id"], replaces_turn_id=previous["turn_id"],
        answer="UNKNOWN", option_code="CTX_R03_PAGE",
    )))
    assert edited["turn_id"] == second["turn_id"]
    assert "guidance" not in edited
    assert "đọc mã" not in edited["options"][0]["example"]
    assert "trang" in edited["safety"]["now"] and "người gọi" not in edited["safety"]["now"]
    assert edited["answers"][0]["option_code"] == "CTX_R03_PAGE"
    reply = valid(client.get("/api/v1/phishing/mira/chat", params=dict(
        intent="NEXT", assessment_id=original["assessment_id"])), "MiraReply")
    assert reply["message"].startswith(edited["safety"]["now"])
    assert "người gọi" not in reply["message"]
    assert inspect_session(case, edited)[2] == Decimal(".58")
    result = ok(client.get(READ + original["assessment_id"]))
    assert result["session"] == edited and result["p1"] == original["p1"]
