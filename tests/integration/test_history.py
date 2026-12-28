"""M10 via HTTP and disposable PostgreSQL with separate API and maintenance grants."""
from concurrent.futures import ThreadPoolExecutor
from uuid import UUID, uuid4

import psycopg
import pytest
from psycopg import sql

from phisinglenai.persistence.grants import grant_cleanup
from phisinglenai.persistence.history import sweep_history
from tests.api.test_context import scenario
from tests.integration.test_database import cluster, disposable_database, pg_tool, upgrade
from tests.integration.test_orchestrator import ANALYZE, BASE, HTML, READ, case, error, identity, ok, request
from tests.integration.test_verification import ANSWER, START, flow, key, submit, valid

LIST = READ[:-1]
ALL = LIST + "?confirm=all"
STATUS = BASE + "/deletions/"
POST = BASE + "/feedback"


def headers():
    return {"Idempotency-Key": key()}


def feedback(aid, target="ASSESSMENT", kind="UNCLEAR"):
    return dict(assessment_id=aid, idempotency_key=key(), kind=kind, target=target)


def test_owner_cursor_is_stable_across_insert_and_delete(case):
    with case.client() as api:
        assert valid(api.get(LIST), "HistoryPage") == dict(items=[], next_cursor=None)
        ids = [ok(api.post(ANALYZE, json=request()))["assessment_id"] for _ in range(4)]
        ok(api.post(ANALYZE, json=request(), headers=case.other))
        first = valid(api.get(LIST+"?limit=2"), "HistoryPage")
        assert [r["assessment_id"] for r in first["items"]] == ids[:1:-1]
        assert "secret-marker" not in str(first) and "snapshot" not in str(first)
        ok(api.post(ANALYZE, json=request()))
        assert api.delete(READ+ids[2], headers=headers()).status_code == 204
        page = valid(api.get(LIST, params=dict(cursor=first["next_cursor"], limit=2)), "HistoryPage")
        assert [r["assessment_id"] for r in page["items"]] == ids[1::-1]
        assert page["next_cursor"] is None
        assert len(api.get(LIST, headers=case.other).json()["items"]) == 1
        assert len(case.stub.calls) == 6


@pytest.mark.parametrize("query", ["limit=0", "limit=101", "cursor=not-a-cursor", "cursor=", "cursor=é"])
def test_reject_bad_page(case, query):
    with case.client() as api:
        error(api.get(LIST+"?"+query), 422)


@pytest.mark.parametrize("suffix", ["", "?confirm=false", "?confirm=all&owner=other", "?confirm=all&confirm=no"])
def test_requires_deliberate_confirmation(case, suffix):
    with case.client() as api:
        error(api.delete(LIST+suffix, headers=headers()), 422)
        error(api.delete(ALL), 422)


def test_frozen_job_replay_and_cleanup_role(case):
    with case.client() as api:
        assert valid(api.get(STATUS+valid(api.delete(ALL, headers=headers()),
                     "DeletionReceipt", 202)["deletion_job_id"]), "DeletionJob")["state"] == "COMPLETE"
        old = [ok(api.post(ANALYZE, json=request(**kw)))["assessment_id"] for kw in ({}, {"html": HTML})]
        foreign = ok(api.post(ANALYZE, json=request(), headers=case.other))["assessment_id"]
        h = headers()
        with ThreadPoolExecutor(2) as pool:
            receipts = list(pool.map(lambda _: valid(api.delete(ALL, headers=h), "DeletionReceipt", 202), range(2)))
        assert receipts[0] == receipts[1]
        path = STATUS + receipts[0]["deletion_job_id"]
        error(api.get(path, headers=case.other), 404)
        new = ok(api.post(ANALYZE, json=request()))
        assert valid(api.delete(ALL, headers=h), "DeletionReceipt", 202) == receipts[0]
        assert valid(api.get(path), "DeletionJob") == dict(state="QUEUED", pending_count=2, finished_at=None)
        role = "sweep_"+uuid4().hex
        with case.db.owner.connect() as db:
            db.execute(sql.SQL("CREATE ROLE {} NOLOGIN").format(sql.Identifier(role)))
            grant_cleanup(db, role)
            db.execute(sql.SQL("SET LOCAL ROLE {}").format(sql.Identifier(role)))
            with pytest.raises(psycopg.errors.InsufficientPrivilege), db.transaction():
                db.execute("SELECT * FROM app.assessment")
            stats = sweep_history(db, case.store, 1)
            assert stats["history_steps"] == 1
        assert valid(api.get(path), "DeletionJob")["state"] == "RUNNING"
        with case.db.owner.connect() as db:
            db.execute(sql.SQL("SET LOCAL ROLE {}").format(sql.Identifier(role)))
            assert not sweep_history(db, case.store)["object_errors"]
            assert not any(sweep_history(db, case.store).values())
            db.execute("RESET ROLE")
            db.execute(sql.SQL("DROP OWNED BY {}").format(sql.Identifier(role)))
            db.execute(sql.SQL("DROP ROLE {}").format(sql.Identifier(role)))
        final = valid(api.get(path), "DeletionJob")
        assert final["state"] == "COMPLETE" and final["pending_count"] == 0 and final["finished_at"]
        for aid in old:
            error(api.get(READ+aid), 410)
        assert [r["assessment_id"] for r in api.get(LIST).json()["items"]] == [new["assessment_id"]]
        assert ok(api.get(READ+foreign, headers=case.other))["assessment_id"] == foreign


def test_delete_private_state_anonymizes_and_preserves_spent_budget(flow, case):
    api, result, first, path = flow
    aid, sid = result["assessment_id"], first["session_id"]
    snap = UUID(result["evidence"][0]["snapshot_id"])
    ref = case.store.root / case.store.ref_for(snap)
    assert ref.is_file()
    valid(api.post(ANSWER, json=submit(first, answer="YES")))
    targets = ["E01", "QUESTION:q03", "ASSESSMENT"]
    ids = [valid(api.post(POST, json=feedback(aid, t)), "FeedbackReceipt", 202)["feedback_id"]
           for t in targets]
    with case.db.owner.connect() as db:
        db.execute("""INSERT INTO app.llm_reservation(assessment_id,owner_hash,status,prompt_version,
                   model_version,sent_count,sent_at) VALUES (%s,repeat('a',64),'TIMEOUT','p','m',1,now())""", (aid,))
    error(api.delete(READ+aid, headers=case.other | headers()), 404)
    error(api.delete(READ+aid), 422)
    h = headers()
    assert api.delete(READ+aid, headers=h).status_code == 204
    assert not ref.exists()
    error(api.delete(READ+aid, headers=h), 410)
    error(api.get(READ+aid), 410)
    error(api.get(READ+aid, headers=case.other), 404)
    error(api.get(path), 410)
    error(api.post(ANSWER, json=submit(first, answer="NO")), 410)
    error(api.post(START, json=dict(assessment_id=aid, idempotency_key=key())), 410)
    error(api.post(POST, json=feedback(aid)), 410)
    with case.db.owner.connect() as db:
        assert db.execute("SELECT sent_count FROM app.llm_reservation WHERE assessment_id=%s", (aid,)).fetchone() == (1,)
        assert db.execute("SELECT 1 FROM app.context_outbox WHERE session_id=%s AND kind='PURGE'", (sid,)).fetchone()
        assert not db.execute("SELECT 1 FROM app.snapshot WHERE id=%s", (snap,)).fetchone()
        assert not db.execute("SELECT 1 FROM app.answer_revision WHERE session_id=%s", (sid,)).fetchone()
        assert not db.execute("SELECT 1 FROM app.idempotency WHERE owner_id=%s AND status='COMPLETE'", (case.owner,)).fetchone()
        rows = db.execute("SELECT owner_id,assessment_id,target FROM app.feedback WHERE id=ANY(%s::uuid[])", (ids,)).fetchall()
        assert set(rows) == {(None, None, t) for t in ("EVIDENCE", "QUESTION", "ASSESSMENT")}


def test_recover_failed_unlink_and_analyze_replay(case, monkeypatch):
    with case.client() as api:
        body = request(html=HTML)
        item = ok(api.post(ANALYZE, json=body))
        with monkeypatch.context() as patch:
            def fail(_):
                raise OSError()
            patch.setattr(case.store, "delete", fail)
            assert api.delete(READ+item["assessment_id"], headers=headers()).status_code == 204
            error(api.post(ANALYZE, json=body), 410)
            with case.db.owner.connect() as db:
                assert sweep_history(db, case.store)["object_errors"] == 1
        with case.db.owner.connect() as db:
            assert sweep_history(db, case.store)["objects"] == 1
            assert not any(sweep_history(db, case.store).values())
        assert not list((case.store.root / "v1").iterdir()) and len(case.stub.calls) == 1


@pytest.mark.parametrize("target,kind", [
    ("E99", "UNCLEAR"), ("ADVICE", "UNHELPFUL"), ("QUESTION:q", "IRRELEVANT_QUESTION"),
    ("QUESTION:q03", "FALSE_POSITIVE"), ("ASSESSMENT", "IRRELEVANT_QUESTION"),
    ("E01", "UNHELPFUL"), ("E01", "PHISHING"), ("QUESTION:secret-marker!", "UNCLEAR"),
])
def test_feedback_rejects_wrong_target_or_kind(flow, target, kind):
    api, result, _, _ = flow
    error(api.post(POST, json=feedback(result["assessment_id"], target, kind)), 422)


def test_granular_feedback_dedupe_ownership_and_advice(flow, case):
    api, result, first, _ = flow
    aid = result["assessment_id"]
    body = feedback(aid, "QUESTION:q03", "IRRELEVANT_QUESTION")
    error(api.post(POST, json=body, headers=case.other), 404)
    error(api.post(POST, json=dict(body, text="secret-marker")), 422)
    with ThreadPoolExecutor(2) as pool:
        sends = list(pool.map(lambda b: valid(api.post(POST, json=b), "FeedbackReceipt", 202),
                              [body, body, dict(body, idempotency_key=key())]))
    assert sends[0] == sends[1] == sends[2]
    error(api.post(POST, json=dict(body, kind="UNCLEAR")), 409)
    valid(api.post(ANSWER, json=submit(first, skip=True)))
    valid(api.post(POST, json=feedback(aid, "ADVICE", "UNHELPFUL")), "FeedbackReceipt", 202)
    assert ok(api.get(READ+aid))["p1"] == result["p1"]
    with case.db.owner.connect() as db:
        assert db.execute("SELECT count(*) FROM app.feedback WHERE assessment_id=%s AND state='PENDING'",
                          (aid,)).fetchone() == (2,)
    with case.db.runtime.connect() as db:
        for stmt in ("DELETE FROM app.assessment", "UPDATE app.feedback SET state='REVIEWED'",
                     "SELECT app.erase_next()"):
            with pytest.raises(psycopg.errors.InsufficientPrivilege), db.transaction():
                db.execute(stmt)


def test_invitation_is_pinned_without_consent_to_explain_or_share(case):
    with case.client() as api:
        first = ok(api.post(ANALYZE, json=request()))
        prefs = BASE+"/preferences"
        disabled = valid(api.patch(prefs, json=dict(idempotency_key=key(), expected_revision=0,
                         invite_verify=False, concise=True)), "Preferences")
        second = ok(api.post(ANALYZE, json=request()))
        assert not second["invite_verify"] and not disabled["contribute_context"]
        assert not disabled["allow_explain"] and not disabled["remember_presentation"]
        valid(api.patch(prefs, json=dict(idempotency_key=key(), expected_revision=1,
                                         invite_verify=True)), "Preferences")
        for item in (first, second):
            assert ok(api.get(READ+item["assessment_id"])) == item
        assert first.get("invite_verify", True) and first["p1"] == second["p1"]


def test_aged_assessment_hidden_before_ttl_worker_and_tie_break(case):
    with case.client() as api:
        ids = [ok(api.post(ANALYZE, json=request()))["assessment_id"] for _ in range(4)]
        with case.db.owner.connect() as db:
            # Backdate only this disposable fixture. Normal code cannot edit assessment rows.
            db.execute("ALTER TABLE app.assessment DISABLE TRIGGER immutable_assessment")
            db.execute("""UPDATE app.assessment SET created_at=now()-
                          CASE WHEN id=%s THEN interval '30 days' ELSE interval '1 day' END
                          WHERE owner_id=%s""", (ids[0], case.owner))
            db.execute("ALTER TABLE app.assessment ENABLE TRIGGER immutable_assessment")
        error(api.get(READ+ids[0]), 410)
        error(api.post(POST, json=feedback(ids[0])), 410)
        error(api.post(START, json=dict(assessment_id=ids[0], idempotency_key=key())), 410)
        page = valid(api.get(LIST+"?limit=2"), "HistoryPage")
        tail = valid(api.get(LIST, params=dict(cursor=page["next_cursor"])), "HistoryPage")
        assert [r["assessment_id"] for r in page["items"]+tail["items"]] == sorted(ids[1:], reverse=True)
        with case.db.owner.connect() as db:
            assert sweep_history(db, case.store)["history_steps"] == 1
            assert not db.execute("SELECT 1 FROM app.assessment WHERE id=%s", (ids[0],)).fetchone()
        error(api.get(READ+ids[0]), 410)
        error(api.get(READ+ids[0], headers=case.other), 404)


def test_restore_queued_cutoff_tombstone_and_file(case, cluster):
    import os

    from psycopg.conninfo import conninfo_to_dict, make_conninfo
    from phisinglenai.persistence.grants import grant_runtime

    with case.client() as api:
        old = ok(api.post(ANALYZE, json=request(html=HTML)))["assessment_id"]
        queued = valid(api.delete(ALL, headers=headers()), "DeletionReceipt", 202)
        newer = ok(api.post(ANALYZE, json=request()))["assessment_id"]
        with case.db.owner.connect() as db:
            assert sweep_history(db, None, 1)["object_errors"] == 1
    info = conninfo_to_dict(case.db.runtime_dsn)
    origin = make_conninfo(cluster, dbname=info["dbname"])
    tools = os.getenv("PG_TEST_BIN") or os.getenv("PG_TEST_CONTAINER")
    case.db.runtime.close()
    case.db.owner.close()
    with disposable_database(cluster, template=None if tools else info["dbname"]) as restored:
        if tools:
            dump = pg_tool(origin, "pg_dump", ["--format=custom", "--no-acl"])
            pg_tool(restored, "pg_restore", ["--no-owner", "--exit-on-error"], dump)
        upgrade(restored, "head")
        with psycopg.connect(restored) as db:
            grant_runtime(db, info["user"])
            assert not db.execute("SELECT has_function_privilege(%s,'app.erase_next()','execute')",
                                  (info["user"],)).fetchone()[0]
            assert sweep_history(db, case.store)["objects"] == 1
            assert db.execute("SELECT state FROM app.deletion_job WHERE id=%s",
                              (queued["deletion_job_id"],)).fetchone() == ("COMPLETE",)
            assert db.execute("SELECT 1 FROM app.history_tombstone WHERE assessment_id=%s", (old,)).fetchone()
            assert db.execute("SELECT id::text FROM app.assessment WHERE owner_id=%s",
                              (case.owner,)).fetchall() == [(newer,)]
    # Reconcile the source queue too. The source DB is shared by this test module.
    with case.db.owner.connect() as db:
        assert sweep_history(db, case.store)["objects"] == 1


class TestUpgrade:
    @pytest.fixture
    def legacy(self, cluster):
        with disposable_database(cluster) as dsn:
            upgrade(dsn, "0009")
            yield dsn

    @pytest.fixture
    def database(self, legacy):
        return lambda: psycopg.connect(legacy)

    def test_upgrade_retains_m9_session_budget_and_feedback(self, legacy, scenario):
        _, _, sid, aid, owner, _ = scenario
        with psycopg.connect(legacy) as db:
            db.execute("""INSERT INTO app.llm_reservation(assessment_id,owner_hash,status,prompt_version,
                       model_version,sent_count,sent_at) VALUES (%s,repeat('a',64),'SUCCESS','p','m',1,now())""", (aid,))
            db.execute("""INSERT INTO app.feedback(id,owner_id,assessment_id,kind,target)
                       VALUES (gen_random_uuid(),%s,%s,'UNCLEAR','QUESTION:q1')""", (owner, aid))
            db.execute("""INSERT INTO app.assessment_manifest
                       (assessment_id,claim_generation,versions,artifact_hash,kb_hash,model_revision,kb_revision,
                        status,level,rule_hits,reasons)
                       VALUES (%s,gen_random_uuid(),'{"bundle":"fixture","schema":"v","extractor":"v",
                        "calibration":"v","kb":"v","questions":"v","taxonomy":"v","policy":"v"}',
                        repeat('a',64),repeat('b',64),0,0,'OK','MEDIUM','{}','{}')""", (aid,))
        upgrade(legacy, "head")
        upgrade(legacy, "head")
        with psycopg.connect(legacy) as db:
            assert db.execute("SELECT invite_verify,selector FROM app.assessment_manifest").fetchone() == (True, "V2")
            assert db.execute("SELECT id FROM app.verification_session").fetchone() == (sid,)
            assert db.execute("SELECT owner_id FROM app.feedback").fetchone() == (owner,)
            db.execute("SELECT app.erase_one(%s,%s)", (owner, aid))
            assert db.execute("SELECT target,owner_id FROM app.feedback").fetchone() == ("QUESTION", None)
            assert db.execute("SELECT sent_count FROM app.llm_reservation").fetchone() == (1,)
            with pytest.raises(psycopg.errors.RaiseException, match="retired assessment"), db.transaction():
                db.execute("INSERT INTO app.assessment(id) VALUES (%s)", (aid,))


def test_unavailable_object_cannot_block_sibling_cleanup(case, monkeypatch):
    with case.client() as api:
        objects = [ok(api.post(ANALYZE, json=request(html=HTML))) for _ in range(2)]
        with monkeypatch.context() as patch:
            def offline(_):
                raise OSError()
            patch.setattr(case.store, "delete", offline)
            for item in objects:
                assert api.delete(READ+item["assessment_id"], headers=headers()).status_code == 204
    first = case.store.ref_for(UUID(objects[0]["evidence"][0]["snapshot_id"]))
    delete = case.store.delete

    def partial(ref):
        if ref == first:
            raise OSError()
        delete(ref)

    with case.db.owner.connect() as db:
        with monkeypatch.context() as patch:
            patch.setattr(case.store, "delete", partial)
            stats = sweep_history(db, case.store)
            assert stats["objects"] == stats["object_errors"] == 1
        assert sweep_history(db, case.store)["objects"] == 1
        assert not db.execute("SELECT 1 FROM app.object_purge").fetchone()


def test_two_cleanup_workers_and_duplicate_deletion_jobs(case, cluster):
    from psycopg.conninfo import conninfo_to_dict
    with case.client() as api:
        ids = [ok(api.post(ANALYZE, json=request(html=HTML)))["assessment_id"] for _ in range(3)]
        jobs = [valid(api.delete(ALL, headers=headers()), "DeletionReceipt", 202)["deletion_job_id"]
                for _ in range(2)]
        assert jobs[0] != jobs[1]

        def work(_):
            with psycopg.connect(cluster, dbname=conninfo_to_dict(case.db.runtime_dsn)["dbname"],
                                  autocommit=True) as db:
                return sweep_history(db, case.store)

        with ThreadPoolExecutor(2) as pool:
            stats = list(pool.map(work, jobs))
        assert sum(row["objects"] for row in stats) == 3
        assert not any(work(None).values())
        for job in jobs:
            assert valid(api.get(STATUS+job), "DeletionJob")["state"] == "COMPLETE"
        for aid in ids:
            error(api.get(READ+aid), 410)
        with case.db.owner.connect() as db:
            assert db.execute("SELECT count(*) FROM app.audit_event WHERE action='DELETE_ASSESSMENT' AND actor_id=%s",
                              (case.owner,)).fetchone() == (3,)
