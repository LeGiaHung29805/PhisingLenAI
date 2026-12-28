"""M8 from OIDC through the restricted application login on a disposable cluster."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import UTC, datetime, timedelta
from hashlib import sha256
import json
import os
from types import SimpleNamespace
from uuid import UUID, uuid4

from fastapi.testclient import TestClient
import psycopg
from psycopg.conninfo import conninfo_to_dict, make_conninfo
import pytest

from phisinglenai.api.dependencies import Principal
from phisinglenai.api.errors import Failure
from phisinglenai.api.main import create_app
from phisinglenai.knowledge.retrieval import Result, Selection
from phisinglenai.persistence import Database
from phisinglenai.persistence.grants import grant_runtime
from tests.integration.test_database import cluster, disposable_database, pg_tool, upgrade
from tests.api.test_integration_contract import schema_for
from tests.integration.test_orchestrator import ANALYZE, BASE, READ, case, error, identity, ok, request
from tests.integration.test_verification import START, ANSWER, submit, valid

SOURCES = "/api/v1/admin/sources"
KB = "/api/v1/admin/knowledge/"
RELEASES = KB + "releases"
REVIEW = KB + "review"
PUBLISH = KB + "publish"
REVOKE = KB + "revoke"
DRAFT = KB + "drafts"
ROLLBACK = "/api/v1/admin/rollback"
CURRENT = BASE + "/releases/current"


def key():
    return str(uuid4())


def when(days):
    return (datetime.now(UTC) + timedelta(days=days)).isoformat()


def hashed(content):
    return sha256(content.encode()).hexdigest()


def registration():
    return dict(uri="https://reference.example/" + key(), license="CC0-1.0",
                content_hash=hashed("approved example"), expires_at=when(5), idempotency_key=key())


def transition(source, state):
    return dict(state=state, expected_revision=source["revision"], reason="REVIEWED", idempotency_key=key())


def package(source):
    return dict(
        id="kb-" + key(), question_version="bank-" + key(), valid_until=when(2),
        items=[dict(id="guard", source_id=source["id"], source_hash=source["content_hash"],
                    guide="Hãy liên hệ tổng đài chính thức.", expires_at=when(3))],
        questions=[dict(id="first", context_code="CTX_R01", prompt="Có tin nhắn riêng thúc ép không?",
                        why="Kiểm tra yêu cầu bên ngoài trang.", separate_event=True),
                   dict(id="next", context_code="CTX_R03", prompt="Bạn đã gửi thông tin chưa?",
                        why="Chọn hướng dẫn.", priority=110)],
        codes=[dict(topic="CHAT", code="URGENT", slot=0, item_id="guard",
                    mappings=[dict(object_key="A", answer="YES", context_code="CTX_R01",
                                   separate_event=True)])],
    )


def draft(doc):
    diff = json.dumps(doc, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return dict(source_ids=sorted({item["source_id"] for item in doc["items"]}),
                diff=diff, hash=hashed(diff), idempotency_key=key())


def review(kb, decision="APPROVED"):
    return dict(candidate_id=kb["id"], hash=kb["hash"], decision=decision,
                reason="REVIEWED", idempotency_key=key())


def publish(kb, version):
    return dict(kb=kb["id"], hash=kb["hash"], questions=kb["question_version"],
                current_version=version, reason="REVIEWED", idempotency_key=key())


def target(kb):
    return kb["id"] + "@" + kb["hash"]


def rollback(kb, version):
    return dict(scope="KNOWLEDGE", target_version=target(kb), current_version=version,
                reason="RECOVERY", idempotency_key=key())


def revoke(kb, version, scope="RELEASE", item=None):
    return dict(scope=scope, release_id=kb["id"], target_id=item or kb["id"], current_version=version,
                reason="INCIDENT", idempotency_key=key())


def post(admin, path, body, schema="Status", role="release"):
    return valid(admin.api.post(path, json=body, headers=getattr(admin, role)), schema)


def version(admin):
    return valid(admin.api.get(RELEASES, headers=admin.release), "KnowledgeReleasePage")["current_version"]


def prepared(admin, doc=None):
    kb = post(admin, DRAFT, draft(doc or package(admin.source)), "KnowledgeRelease", "editor")
    post(admin, REVIEW, review(kb), role="reviewer")
    return kb


def deploy(admin):
    kb = prepared(admin)
    post(admin, PUBLISH, publish(kb, version(admin)))
    return kb


@pytest.fixture
def admin(case, identity):
    _, bearer = identity
    with case.db.owner.connect() as db:
        roles = dict(editor=["KB_EDITOR", "KB_REVIEWER"], reviewer=["KB_REVIEWER"],
                     release=["RELEASER"], other=["RELEASER"], auditor=["AUDITOR"])
        actor = {}
        for name, grants in roles.items():
            uid = uuid4()
            actor[name] = bearer(uid)
            db.execute("INSERT INTO app.principal(id,subject) VALUES (%s,%s)", (uid, str(uid)))
            for role in grants:
                db.execute("INSERT INTO app.role_grant VALUES (%s,%s)", (uid, role))
        db.execute("DELETE FROM app.deployment WHERE scope='KNOWLEDGE'")
    with case.client(requests_per_minute=400) as api:
        env = SimpleNamespace(api=api, **actor)
        source = post(env, SOURCES, registration(), "Source", "editor")
        env.source = valid(api.patch(SOURCES+"/"+source["id"], headers=env.release,
                                     json=transition(source, "APPROVED")), "Source")
        yield env


def test_review_hash_separation_and_immutable_publication(admin, case):
    api = admin.api
    error(api.get(CURRENT), 503)
    assert version(admin) == "NONE@0"
    body = draft(package(admin.source))
    error(api.post(DRAFT, json=body), 403)
    error(api.post(DRAFT, headers=admin.editor, json=dict(body, hash="b"*64)), 422)
    kb = post(admin, DRAFT, body, "KnowledgeRelease", "editor")
    assert post(admin, DRAFT, body, "KnowledgeRelease", "editor") == kb
    assert kb["state"] == "DRAFT"
    page = valid(api.get(RELEASES, headers=admin.reviewer, params={"candidate_id": kb["id"]}),
                 "KnowledgeReleasePage")
    item, = page["items"]
    assert item["diff"] == body["diff"] and hashed(item["diff"]) == kb["hash"]
    command = review(kb)
    error(api.post(REVIEW, headers=admin.editor, json=command), 403)
    error(api.post(REVIEW, headers=admin.reviewer, json=dict(command, hash="a"*64)), 409)
    error(api.post(PUBLISH, headers=admin.release, json=publish(kb, "NONE@0")), 409)
    assert post(admin, REVIEW, command, role="reviewer") == {"status": "ok"}
    post(admin, REVIEW, command, role="reviewer")
    error(api.post(REVIEW, headers=admin.reviewer, json=review(kb, "REJECTED")), 409)
    issue = publish(kb, "NONE@0")
    for wrong in (dict(questions="wrong"), dict(hash="f"*64)):
        error(api.post(PUBLISH, headers=admin.release, json=dict(issue, **wrong)), 409)
    post(admin, PUBLISH, issue)
    post(admin, PUBLISH, issue)
    assert version(admin) == target(kb)+"@1"
    current = valid(api.get(CURRENT), "CurrentRelease")
    assert current["release"] == kb["id"] and current["question_version"] == kb["question_version"]
    assert api.get(BASE+"/ready").status_code == 200
    original = ok(api.post(ANALYZE, json=request()))
    assert original["versions"]["kb"] == kb["id"]
    assert original["versions"]["questions"] == kb["question_version"]
    session = valid(api.post(START, json=dict(assessment_id=original["assessment_id"], idempotency_key=key())))
    assert session["pending_question_id"] == "first"
    answered = valid(api.post(ANSWER, json=submit(session, answer="YES")))
    assert answered["pending_question_id"] == "next"
    with case.db.owner.connect() as db:
        events = db.execute("""SELECT action,reason,result,trace_id FROM app.audit_event
                             WHERE resource=%s ORDER BY id""", (kb["id"],)).fetchall()
        assert [(r[0], r[2]) for r in events] == [
            ("KB_DRAFT", "COMMITTED"), ("RELEASE_READ", "ALLOW"),
            ("KB_REVIEW", "COMMITTED"), ("KB_PUBLISH", "COMMITTED"),
        ]
        assert len({r[3] for r in events if r[3]}) == 4
        for statement in ("UPDATE app.knowledge_document SET body='{}' WHERE release_id=%s",
                          "UPDATE app.question SET prompt='changed' WHERE release_id=%s",
                          "DELETE FROM app.context_mapping WHERE release_id=%s"):
            with pytest.raises(psycopg.errors.RaiseException), db.transaction():
                db.execute(statement, (kb["id"],))


def test_sources_are_metadata_only_scoped_and_cas(admin, case, capsys):
    api = admin.api
    record = registration()
    error(api.post(SOURCES, headers=admin.reviewer, json=record), 403)
    error(api.get(SOURCES, headers=admin.auditor), 403)
    for bad in ("http://test.example/a", "https://user@source.example",
                "https://source.example/?token=secret-marker", "file:///x", "https://host"):
        error(api.post(SOURCES, headers=admin.editor, json=dict(record, uri=bad)), 422)
    error(api.post(SOURCES, headers=admin.editor, json=dict(record, expires_at=when(-1))), 422)
    source = post(admin, SOURCES, record, "Source", "editor")
    assert source["state"] == "PENDING" and source["revision"] == 0
    replay = api.post(SOURCES, headers=admin.editor, json=record)
    assert valid(replay, "Source") == source
    with case.db.owner.connect() as db:
        assert db.execute("""SELECT action,result,env,resource FROM app.audit_event
                             WHERE trace_id=%s""", (replay.headers["X-Trace-Id"],)).fetchall() == [
            ("KNOWLEDGE_REPLAY", "REPLAY", case.settings.env, "SOURCE_REGISTER")]
    error(api.post(SOURCES, headers=admin.editor, json=dict(record, idempotency_key=key())), 409)
    error(api.post(SOURCES, headers=admin.editor, json=dict(record, license="other")), 409)
    error(api.post(DRAFT, headers=admin.editor, json=draft(package(source))), 409)
    path = SOURCES + "/" + source["id"]
    change = transition(source, "APPROVED")
    error(api.patch(path, headers=admin.editor, json=change), 403)
    error(api.patch(path, headers=admin.release, json=dict(change, reason="secret-marker")), 422)
    rejected = valid(api.patch(path, headers=admin.release, json=transition(source, "REJECTED")), "Source")
    assert rejected["revision"] == 1 and rejected["state"] == "REJECTED"
    error(api.patch(path, headers=admin.release, json=change), 409)
    error(api.patch(path, headers=admin.release, json=transition(rejected, "APPROVED")), 409)
    error(api.post(DRAFT, headers=admin.editor, json=draft(package(source))), 409)
    page = valid(api.get(SOURCES, headers=admin.editor, params={"limit": 1}), "SourcePage")
    second = valid(api.get(SOURCES, headers=admin.release, params={"cursor": page["next_cursor"]}),
                   "SourcePage")
    assert page["items"][0] not in second["items"]
    error(api.get(SOURCES, headers=admin.editor, params={"limit": 101}), 422)
    error(api.get(RELEASES, headers=admin.editor, params={"cursor": "secret-marker?"}), 422)
    with case.db.owner.connect() as db:
        changes = db.execute("SELECT action,reason,resource FROM app.audit_event WHERE resource=%s ORDER BY id",
                             (source["id"],)).fetchall()
        assert changes == [("SOURCE_REGISTER", "SUBMITTED", source["id"]),
                           ("SOURCE_CHANGE", "REVIEWED", source["id"])]
    logs = capsys.readouterr().out
    for marker in ("secret-marker", "reference.example", record["idempotency_key"], "Bearer "):
        assert marker not in logs


def test_validation_and_rejected_draft_never_releases(admin):
    api = admin.api
    doc = package(admin.source)
    bad = [
        dict(doc, questions=[]), dict(doc, items=[doc["items"][0]]*2),
        dict(doc, codes=[dict(doc["codes"][0], item_id="unknown")]),
        dict(doc, questions=[dict(doc["questions"][0], prompt="<b>prompt</b>")]),
        dict(doc, valid_until=when(6)), dict(doc, private_context="secret-marker"),
        dict(doc, questions=[dict(doc["questions"][0], weight=1)]),
    ]
    for candidate in bad:
        error(api.post(DRAFT, headers=admin.editor, json=draft(candidate)), 422)
    body = draft(doc)
    for candidate in (dict(source_ids=[key()]), dict(source_ids=[admin.source["id"]]*2),
                      dict(diff='{"a":1,"a":2}', hash=hashed('{"a":1,"a":2}'))):
        error(api.post(DRAFT, headers=admin.editor, json=dict(body, **candidate)), 422)
    item = doc["items"][0]
    error(api.post(DRAFT, headers=admin.editor, json=draft(dict(doc, items=[dict(item, source_hash="0"*64)]))), 409)
    kb = post(admin, DRAFT, body, "KnowledgeRelease", "editor")
    post(admin, REVIEW, review(kb, "REJECTED"), role="reviewer")
    error(api.post(REVIEW, headers=admin.reviewer, json=review(kb)), 409)
    error(api.post(PUBLISH, headers=admin.release, json=publish(kb, version(admin))), 409)
    error(api.post(ROLLBACK, headers=admin.release, json=rollback(kb, version(admin))), 409)
    assert version(admin) == "NONE@0"


def test_concurrent_publish_rollback_and_old_session(admin, case):
    api = admin.api
    one, two = prepared(admin), prepared(admin)
    with (closing(Database(case.db.runtime_dsn)) as pool,
          TestClient(create_app(case.settings, database=pool)) as second,
          ThreadPoolExecutor(2) as executor):
        jobs = [executor.submit(client.post, PUBLISH, headers=actor, json=publish(kb, "NONE@0"))
                for client, actor, kb in ((api, admin.release, one), (second, admin.other, two))]
        replies = [job.result() for job in jobs]
    assert sorted(r.status_code for r in replies) == [200, 409]
    if replies[0].status_code != 200:
        one, two = two, one
    first_version = version(admin)
    assert first_version == target(one)+"@1"
    original = ok(api.post(ANALYZE, json=request()))
    aid = original["assessment_id"]
    start = valid(api.post(START, json=dict(assessment_id=aid, idempotency_key=key())))
    error(api.post(ROLLBACK, headers=admin.release, json=rollback(two, first_version)), 409)
    post(admin, PUBLISH, publish(two, first_version))
    assert version(admin) == target(two)+"@2"
    new = ok(api.post(ANALYZE, json=request()))
    assert new["versions"]["questions"] == two["question_version"]
    assert ok(api.get(READ + aid)) == dict(original, session=start)
    valid(api.post(ANSWER, json=submit(start, answer="NO")))
    back = rollback(one, version(admin))
    error(api.post(ROLLBACK, headers=admin.reviewer, json=back), 403)
    post(admin, ROLLBACK, back)
    post(admin, ROLLBACK, back)
    assert version(admin) == target(one)+"@3"
    error(api.post(REVOKE, headers=admin.release, json=revoke(two, first_version)), 409)
    assert valid(api.get(CURRENT), "CurrentRelease")["release"] == one["id"]
    assert ok(api.get(READ+new["assessment_id"])) == new
    with case.db.owner.connect() as db:
        rows = db.execute("""SELECT action FROM app.audit_event WHERE resource IN (%s,%s)
                            AND action IN ('KB_PUBLISH','KB_ROLLBACK') ORDER BY id""",
                          (one["id"], two["id"])).fetchall()
        assert rows == [("KB_PUBLISH",), ("KB_PUBLISH",), ("KB_ROLLBACK",)]


@pytest.mark.parametrize("scope", ["RELEASE", "ITEM", "SOURCE", "EXPIRY"])
def test_revoke_existing_session_or_expire_source(admin, case, scope):
    api = admin.api
    kb = deploy(admin)
    original = ok(api.post(ANALYZE, json=request()))
    aid = original["assessment_id"]
    start = valid(api.post(START, json=dict(assessment_id=aid, idempotency_key=key())))
    path = READ+aid+"/sessions/"+start["session_id"]+"/context"
    body = dict(revision=0, idempotency_key=key(), topic="CHAT", code="URGENT", object_key="A")
    preview = valid(api.post(path+"/proposals", json=body), "ProposalReceipt", 201)
    with case.db.owner.connect() as db:
        db.execute("""INSERT INTO app.advice VALUES (%s,0,%s,NULL,'old text','[]')""", (aid, kb["id"]))
    old = version(admin)
    if scope == "SOURCE":
        valid(api.patch(SOURCES+"/"+admin.source["id"], headers=admin.release,
                        json=transition(admin.source, "REVOKED")), "Source")
    elif scope == "EXPIRY":
        with case.db.owner.connect() as db:
            db.execute("UPDATE app.source SET expires_at=now() WHERE id=%s", (admin.source["id"],))
    else:
        command = revoke(kb, old, scope, "guard" if scope == "ITEM" else None)
        receipt = post(admin, REVOKE, command, "RevokeReceipt")
        assert post(admin, REVOKE, command, "RevokeReceipt") == receipt
        assert receipt["epoch"] >= 2
        error(api.post(REVOKE, headers=admin.release, json=dict(command, idempotency_key=key())), 409)
    if scope != "EXPIRY":
        assert version(admin) != old
        with case.db.owner.connect() as db:
            assert not db.execute("SELECT 1 FROM app.advice WHERE assessment_id=%s", (aid,)).fetchone()
    for route in (CURRENT, BASE+"/ready"):
        error(api.get(route), 503)
    error(api.post(ANALYZE, json=request()), 503)
    error(api.post(ANSWER, json=submit(start, answer="YES")), 409)
    error(api.post(path+"/confirm", json=dict(revision=0, request_id=key(),
                                              proposal_id=preview["proposal_id"])), 409)
    result = ok(api.get(READ+aid))
    fallback = result.pop("session")
    assert fallback["stop_reason"] == "SOURCE_UNAVAILABLE"
    assert "old text" not in str(fallback) and not fallback["next_question"]
    assert result == original


def test_no_partial_release_on_audit_failure(admin, case):
    kb = prepared(admin)
    command = publish(kb, version(admin))
    with case.db.owner.connect() as db:
        db.execute("""CREATE TRIGGER simulated_outage BEFORE INSERT ON app.audit_event
                   FOR EACH ROW EXECUTE FUNCTION app.block_mutation()""")
    try:
        error(admin.api.post(PUBLISH, headers=admin.release, json=command), 503)
        error(admin.api.get(RELEASES, headers=admin.release), 503)
        with case.db.owner.connect() as db:
            assert db.execute("SELECT version FROM app.knowledge_pointer").fetchone() == ("NONE@0",)
            assert db.execute("SELECT state FROM app.knowledge_release WHERE id=%s",
                              (kb["id"],)).fetchone() == ("APPROVED",)
            for table in ("question", "context_code", "context_mapping", "knowledge_item"):
                assert not db.execute(f"SELECT 1 FROM app.{table} WHERE release_id=%s", (kb["id"],)).fetchone()
    finally:
        with case.db.owner.connect() as db:
            db.execute("DROP TRIGGER simulated_outage ON app.audit_event")
    post(admin, PUBLISH, command)
    assert version(admin) == target(kb)+"@1"


def active_context(admin, *, code="URGENT"):
    api = admin.api
    aid = ok(api.post(ANALYZE, json=request()))["assessment_id"]
    first = valid(api.post(START, json=dict(assessment_id=aid, idempotency_key=key())))
    sid = first["session_id"]
    path = READ+aid+"/sessions/"+sid+"/context"
    if code:
        body = dict(revision=0, idempotency_key=key(), topic="CHAT", code=code, object_key="A")
        preview = valid(api.post(path+"/proposals", json=body), "ProposalReceipt", 201)
        valid(api.post(path+"/confirm", json=dict(revision=0, request_id=key(),
                                                  proposal_id=preview["proposal_id"])), "ContextReceipt")
    return UUID(aid), UUID(sid)


def test_exact_retrieval_with_held_out_expectations(admin, case):
    # Only the package is indexed. The expected citations are test data.
    doc = package(admin.source)
    doc["items"].append(dict(doc["items"][0], id="payment", guide="Kiểm tra giao dịch trong ứng dụng."))
    doc["codes"].append(dict(topic="CHAT", code="TRANSFER", slot=1, item_id="payment"))
    kb = prepared(admin, doc)
    post(admin, PUBLISH, publish(kb, version(admin)))
    index = admin.api.app.state.knowledge
    owner = Principal(case.owner, "USER")
    for code, expected in (("URGENT", "guard"), ("TRANSFER", "payment"), (None, None)):
        aid, sid = active_context(admin, code=code)
        selected = index.select(owner, aid, sid)
        if not expected:
            assert selected == Result("MISS")
            continue
        assert isinstance(selected, Selection)
        result = index.resolve(owner, selected)
        citation, = result.citations
        assert result.status == "MATCH" and citation.item_id == expected
        assert citation.release == kb["id"] and citation.source_hash == admin.source["content_hash"]
        assert str(sid) not in str(index._options) and citation.guide not in str(index._options)
        with case.db.owner.connect() as db:
            outsider = db.execute("""SELECT principal_id FROM app.role_grant
                                   WHERE role='USER' AND principal_id<>%s LIMIT 1""", (case.owner,)).fetchone()[0]
        with pytest.raises(Failure) as denied:
            index.resolve(Principal(outsider, "USER"), selected)
        assert denied.value.status == 404
        with pytest.raises(Failure) as denied:
            index.select(owner, uuid4(), sid)
        assert denied.value.status == 404


@pytest.mark.parametrize("change", ["release", "item", "source", "card", "answer", "expire", "delete"])
def test_inflight_lookup_is_rechecked_with_warm_caches(admin, case, change):
    kb = deploy(admin)
    aid, sid = active_context(admin)
    owner = Principal(case.owner, "USER")
    with case.client() as other:
        a, b = admin.api.app.state.knowledge, other.app.state.knowledge
        selected = a.select(owner, aid, sid)
        assert selected == b.select(owner, aid, sid)
        assert a.resolve(owner, selected).status == "MATCH"
        if change == "source":
            valid(admin.api.patch(SOURCES+"/"+admin.source["id"], headers=admin.release,
                                  json=transition(admin.source, "REVOKED")), "Source")
        elif change == "expire":
            with case.db.owner.connect() as db:
                db.execute("UPDATE app.source SET expires_at=now() WHERE id=%s", (admin.source["id"],))
        elif change in {"answer", "delete"}:
            if change == "answer":
                session = ok(admin.api.get(READ+str(aid)))["session"]
                valid(admin.api.post(ANSWER, json=submit(session, answer="UNKNOWN")))
            else:
                assert admin.api.delete(BASE+"/verify/sessions/"+str(sid),
                                        headers={"Idempotency-Key": key()}).status_code == 204
            with pytest.raises(Failure) as stale:
                b.resolve(owner, selected)
            assert stale.value.status == (409 if change == "answer" else 410)
            return
        else:
            item = "guard" if change == "item" else None
            if change == "card":
                with case.db.owner.connect() as db:
                    item = str(db.execute("""
                        INSERT INTO app.context_card(scope,positive_codes,signature,guide_release,guide_id,
                            support_count,state,author_id,reviewer_id,expires_at)
                        SELECT 'test',ARRAY['CTX_R01'],%s,id,'guard',6,'PUBLISHED',author_id,reviewer_id,valid_until
                        FROM app.knowledge_release WHERE id=%s RETURNING id
                    """, (hashed(key()), kb["id"])).fetchone()[0])
            post(admin, REVOKE, revoke(kb, version(admin), change.upper(), item), "RevokeReceipt")
        for worker in (a, b):
            assert worker.resolve(owner, selected) == Result("REVOKED")
            fresh = worker.select(owner, aid, sid)
            if change == "card":
                assert fresh.epoch > selected.epoch
                with case.db.owner.connect() as db:
                    assert db.execute("SELECT state FROM app.context_card WHERE id=%s", (item,)).fetchone() == ("REVOKED",)
            else:
                assert fresh == Result("REVOKED")


def test_revoke_during_model_work_cancels_pending_gate_one(admin, case):
    kb = deploy(admin)
    start = case.counts()[:2]

    def interrupt(item):
        with case.client() as second:
            cmd = revoke(kb, version(admin))
            valid(second.post(REVOKE, headers=admin.release, json=cmd), "RevokeReceipt")

    case.stub.hook = interrupt
    error(admin.api.post(ANALYZE, json=request()), 503)
    assert case.counts()[:2] == start
    error(admin.api.get(CURRENT), 503)


def test_incompatible_rollback_and_stale_approved_sources(admin, case):
    first = deploy(admin)
    second = deploy(admin)
    post(admin, REVOKE, revoke(first, version(admin), "ITEM", "guard"), "RevokeReceipt")
    error(admin.api.post(ROLLBACK, headers=admin.release, json=rollback(first, version(admin))), 409)
    assert valid(admin.api.get(CURRENT), "CurrentRelease")["release"] == second["id"]
    third = prepared(admin)
    valid(admin.api.patch(SOURCES+"/"+admin.source["id"], headers=admin.release,
                          json=transition(admin.source, "REVOKED")), "Source")
    error(admin.api.post(PUBLISH, headers=admin.release, json=publish(third, version(admin))), 409)


def test_database_privileges_and_audit_scope(admin, case):
    kb = deploy(admin)
    with case.db.runtime.connect() as db:
        for operation in (
            "UPDATE app.knowledge_release SET state='PUBLISHED'",
            "UPDATE app.source SET state='APPROVED'",
            "DELETE FROM app.knowledge_document",
            "UPDATE app.knowledge_control SET epoch=0",
            "INSERT INTO app.knowledge_item DEFAULT VALUES",
            "DELETE FROM app.knowledge_change",
            "SELECT app.publish_package('x','{}')",
        ):
            with pytest.raises(psycopg.errors.InsufficientPrivilege), db.transaction():
                db.execute(operation)
        with pytest.raises(psycopg.Error) as err, db.transaction():
            db.execute("SELECT app.manage_knowledge(%s,'KB_REVOKE',%s,'{}')", (case.owner, uuid4()))
        assert err.value.sqlstate == "P0403"
    with case.db.owner.connect() as db:
        row = db.execute("""SELECT t.data_redacted, e.before_version, e.after_version
            FROM app.audit_event e JOIN app.trace_event t USING(trace_id)
            WHERE e.resource=%s AND e.action='KB_PUBLISH' AND t.stage='request_finished'""",
                         (kb["id"],)).fetchone()
        assert row == ({"operation": "publish_knowledge", "http_status": 200}, "NONE@0", target(kb)+"@1")


def test_restore_reconciles_provenance_and_revocation(cluster, admin, case):
    active, revoked = deploy(admin), deploy(admin)
    post(admin, ROLLBACK, rollback(active, version(admin)))
    cmd = revoke(revoked, version(admin), "ITEM", "guard")
    confirmation = post(admin, REVOKE, cmd, "RevokeReceipt")
    current = version(admin)
    info = conninfo_to_dict(case.db.runtime_dsn)
    origin = make_conninfo(cluster, dbname=info["dbname"])
    tools = os.getenv("PG_TEST_BIN") or os.getenv("PG_TEST_CONTAINER")
    case.db.owner.close()
    case.db.runtime.close()
    with disposable_database(cluster, template=None if tools else info["dbname"]) as restored:
        if tools:
            dump = pg_tool(origin, "pg_dump", ["--format=custom", "--no-acl"])
            pg_tool(restored, "pg_restore", ["--no-owner", "--exit-on-error"], dump)
        upgrade(restored, "head")
        with psycopg.connect(restored) as db:
            grant_runtime(db, info["user"])
            assert db.execute("""SELECT has_function_privilege(
                              %s,'app.publish_package(text,jsonb)','EXECUTE')""",
                              (info["user"],)).fetchone() == (False,)
            assert db.execute("SELECT version,epoch FROM app.knowledge_pointer").fetchone() == (
                current, confirmation["epoch"])
            assert db.execute("SELECT id FROM app.live_knowledge WHERE id IN (%s,%s)",
                              (active["id"], revoked["id"])).fetchall() == [(active["id"],)]
        dsn = make_conninfo(case.db.runtime_dsn, dbname=conninfo_to_dict(restored)["dbname"])
        with (closing(Database(dsn)) as pool,
              TestClient(create_app(case.settings, database=pool), headers=case.auth) as api):
            assert valid(api.get(CURRENT), "CurrentRelease")["release"] == active["id"]
            replay = valid(api.post(REVOKE, json=cmd, headers=admin.release), "RevokeReceipt")
            assert replay == confirmation
            error(api.post(ROLLBACK, json=rollback(revoked, current), headers=admin.release), 409)


def test_two_uvicorn_processes_see_the_same_release_and_revoke(admin, case, tmp_path):
    from socket import socket

    import httpx

    from frontend.tests.test_assessment_browser import workers

    banks = [prepared(admin), prepared(admin)]
    with socket() as first, socket() as second:
        for sock in (first, second):
            sock.bind(("127.0.0.1", 0))
        urls = [f"http://127.0.0.1:{s.getsockname()[1]}" for s in (first, second)]
        with (workers(case, case.settings, [first, second], tmp_path),
              httpx.Client(trust_env=False, timeout=15) as client,
              ThreadPoolExecutor(2) as pool):
            requests = [pool.submit(client.post, urls[i]+PUBLISH, headers=role,
                                    json=publish(banks[i], "NONE@0"))
                        for i, role in enumerate((admin.release, admin.other))]
            statuses = [job.result().status_code for job in requests]
            assert sorted(statuses) == [200, 409]
            winner = banks[statuses.index(200)]
            for origin in urls:
                assert valid(client.get(origin+CURRENT, headers=case.auth), "CurrentRelease")["release"] == winner["id"]
            original = ok(client.post(urls[0]+ANALYZE, json=request(), headers=case.auth))
            aid = original["assessment_id"]
            session = valid(client.post(urls[1]+START, headers=case.auth,
                                        json=dict(assessment_id=aid, idempotency_key=key())))
            assert session["pending_question_id"] == "first"
            valid(client.post(urls[0]+REVOKE, headers=admin.release,
                              json=revoke(winner, version(admin))), "RevokeReceipt")
            error(client.post(urls[1]+ANSWER, headers=case.auth, json=submit(session, answer="YES")), 409)
            result = ok(client.get(urls[1]+READ+aid, headers=case.auth))
            assert result.pop("session")["stop_reason"] == "SOURCE_UNAVAILABLE" and result == original

def test_release_content_requires_a_kb_grant_and_records_the_grant_used(admin, case, identity):
    viewer = uuid4()
    with case.db.owner.connect() as db:
        db.execute("INSERT INTO app.principal(id,subject) VALUES (%s,%s)",(viewer,str(viewer)))
        for role in ("AUDITOR","KB_REVIEWER"):
            db.execute("INSERT INTO app.role_grant VALUES (%s,%s)",(viewer,role))
    body = draft(package(admin.source))
    kb = post(admin, DRAFT, body, "KnowledgeRelease", "editor")
    query = {"candidate_id": kb["id"]}
    history = valid(admin.api.get(RELEASES,headers=admin.auditor),"KnowledgeReleasePage")
    assert history["items"] and all(not row.get("diff") for row in history["items"])
    denied = admin.api.get(RELEASES,headers=admin.auditor,params=query)
    error(denied,403)
    allowed = admin.api.get(RELEASES,headers=identity[1](viewer),params=query)
    assert valid(allowed,"KnowledgeReleasePage")["items"][0]["diff"] == body["diff"]
    with case.db.owner.connect() as db:
        assert db.execute("SELECT result FROM app.audit_event WHERE trace_id=%s",
                          (denied.headers["x-trace-id"],)).fetchall() == [("DENY",)]
        assert db.execute("""SELECT action,actor_role,result,resource FROM app.audit_event WHERE trace_id=%s""",
                          (allowed.headers["x-trace-id"],)).fetchall() == [
            ("RELEASE_READ","KB_REVIEWER","ALLOW",kb["id"])]
