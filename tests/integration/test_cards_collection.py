"""T032/T033 through the real API, OIDC, migrated DB and a separate worker grant."""

import os
from uuid import uuid4

import psycopg
import pytest
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict

from phisinglenai.knowledge.collection import work
from phisinglenai.persistence.grants import grant_collection, grant_observer
from tests.integration.test_advice import begin, finish
from tests.integration.test_knowledge import SOURCES, admin, deploy, key, transition
from tests.integration.test_orchestrator import READ, case, error, identity, ok
from tests.integration.test_trace_detail import grant
from tests.integration.test_verification import PREFS, valid

CARDS = "/api/v1/context/cards"
DECIDE = "/api/v1/context/decision"
JOBS = "/api/v1/admin/collection/jobs"


@pytest.fixture
def worker(case):
    role = "collector_" + uuid4().hex
    with psycopg.connect(
        os.environ["CONTEXT_TEST_DSN"],
        dbname=conninfo_to_dict(case.db.runtime_dsn)["dbname"],
        autocommit=True,
    ) as db:
        db.execute(sql.SQL("CREATE ROLE {}").format(sql.Identifier(role)))
        try:
            grant_collection(db, role)
            with pytest.raises(ValueError):
                grant_observer(db, role)
            db.execute(sql.SQL("SET ROLE {}").format(sql.Identifier(role)))
            for table in ("app.answer_revision", "app.context_card", "app.source", "app.collection_job"):
                with pytest.raises(psycopg.errors.InsufficientPrivilege):
                    db.execute("SELECT * FROM " + table)
            yield db
        finally:
            db.execute("RESET ROLE")
            db.execute(sql.SQL("DROP OWNED BY {}").format(sql.Identifier(role)))
            db.execute(sql.SQL("DROP ROLE {}").format(sql.Identifier(role)))


def opt(api, enabled):
    current = valid(api.get(PREFS), "Preferences")
    return valid(
        api.patch(
            PREFS,
            json=dict(
                expected_revision=current["revision"], contribute_context=enabled, idempotency_key=key()
            ),
        ),
        "Preferences",
    )


def contribute(case, headers, repeat=1):
    with case.client() as api:
        api.headers.update(headers)
        opt(api, True)
        for _ in range(repeat):
            _, first = begin(api, include=False)
            finish(api, first, "YES", "NO")


def decision(card, action):
    return dict(
        card_id=card["card_id"],
        current_version=card["current_version"],
        action=action,
        reason="REVIEWED",
        idempotency_key=key(),
    )


def test_aggregate_consent_threshold_review_publish_revoke(admin, case, identity, worker):
    bank = deploy(admin)
    api = admin.api
    error(api.get(CARDS), 403)
    error(api.get(CARDS + "?owner=1", headers=admin.release), 422)

    def cohort():
        return worker.execute("SELECT app.propose_cards('test')").fetchone()[0]

    def cards():
        return [
            c
            for c in valid(api.get(CARDS, headers=admin.reviewer), "Cards")
            if c["guide_release"] == bank["id"]
        ]

    # Opting in after the assessment is too late. Multiple sessions count once.
    finish(api, begin(api, include=False)[1], "YES", "NO")
    opt(api, True)
    for count in [2, 1, 1, 1]:
        contribute(case, grant(case, identity, "USER")[1], count)
    assert cohort() == 0 and cards() == []
    _, fifth = grant(case, identity, "USER")
    contribute(case, fifth)
    assert cohort() == 1 and cohort() == 0
    (card,) = cards()
    assert card["scope"] == "T01" and card["positive"] == [1] and card["guide_key"] == "guard"
    approve = decision(card, "approve")
    error(api.post(DECIDE, json=approve, headers=admin.editor), 403)
    error(api.post(DECIDE, json=approve, headers=admin.release), 403)
    error(api.post(DECIDE, json=dict(approve, reason="personal data"), headers=admin.reviewer), 422)
    with case.client() as user:
        user.headers.update(fifth)
        opt(user, False)
        assert cards() == []
        error(api.post(DECIDE, json=approve, headers=admin.reviewer), 404)
        opt(user, True)
        assert cards() == []
    contribute(case, fifth)
    both, dual = grant(case, identity, "KB_REVIEWER")
    with case.db.owner.connect() as db:
        db.execute("INSERT INTO app.role_grant VALUES (%s,'RELEASER')", (both,))
    reviewed = valid(api.post(DECIDE, json=approve, headers=dual), "Card")
    assert valid(api.post(DECIDE, json=approve, headers=dual), "Card") == reviewed
    assert reviewed["state"] == "APPROVED"
    with case.client() as user:
        user.headers.update(fifth)
        opt(user, False)
        error(api.post(DECIDE, json=approve, headers=dual), 404)
        error(api.post(DECIDE, json=decision(reviewed, "publish"), headers=admin.release), 404)
    contribute(case, fifth)
    error(api.post(DECIDE, json=decision(reviewed, "publish"), headers=dual), 403)
    error(api.post(DECIDE, json=decision(card, "publish"), headers=admin.release), 409)
    live = valid(api.post(DECIDE, json=decision(reviewed, "publish"), headers=admin.release), "Card")
    assert live["state"] == "PUBLISHED"
    original, first = begin(api, include=False)
    result = finish(api, first, "YES", "NO")
    assert result["lookup"] == "MATCH" and result["citations"][-1].endswith(":" + str(card["card_id"]))
    revoked = valid(api.post(DECIDE, json=decision(live, "revoke"), headers=admin.release), "Card")
    assert revoked["state"] == "REVOKED" and cohort() == 0
    assert ok(api.get(READ + original["assessment_id"]))["session"]["citations"] == []


def schedule(admin, cadence="DAILY"):
    return dict(source_id=admin.source["id"], schedule=cadence, idempotency_key=key(), reason="REVIEWED")


def queue(admin, body):
    return valid(admin.api.post(JOBS, json=body, headers=admin.release), "JobEntry")


def test_collection_one_active_dedup_stop_and_revocation(admin, case, worker):
    api = admin.api
    body = schedule(admin)
    error(api.post(JOBS, json=body, headers=admin.reviewer), 403)
    error(api.post(JOBS, json=dict(body, schedule="1s"), headers=admin.release), 422)
    error(api.post(JOBS, json=dict(body, uri=admin.source["uri"]), headers=admin.release), 422)
    initial = queue(admin, body)
    assert initial == queue(admin, body) and initial["state"] == "QUEUED"
    error(api.post(JOBS, json=schedule(admin), headers=admin.release), 409)

    def latest():
        rows = valid(api.get(JOBS, headers=admin.release), "JobEntryPage")["items"]
        return next(j for j in rows if j["id"] == initial["id"])

    allow = {admin.source["uri"]}
    content = lambda uri: ("b" * 64, None)
    assert work(worker, "test", allow, content) == "CHANGED"
    assert latest()["next_run_at"] and latest()["content_hash"] == "b" * 64
    assert work(worker, "test", allow, content) is None
    with psycopg.connect(
        os.environ["CONTEXT_TEST_DSN"],
        dbname=conninfo_to_dict(case.db.runtime_dsn)["dbname"],
        autocommit=True,
    ) as db:

        def due():
            db.execute("UPDATE app.collection_job SET next_run_at=now() WHERE id=%s", (initial["id"],))

        due()
        assert work(worker, "test", allow, content) == "DUPLICATE"
        assert (
            latest()["duplicates"] == 1
            and latest()["last_outcome"] == "DUPLICATE"
            and latest()["changed"]
        )
        due()

        def stop(uri):
            route = JOBS + "/" + initial["id"] + "/stop"
            command = dict(expected_revision=0, reason="INCIDENT", idempotency_key=key())
            error(api.post(route, headers=admin.release, json=command), 409)
            command["expected_revision"] = latest()["revision"]
            stopped = valid(api.post(route, headers=admin.release, json=command), "JobEntry")
            assert stopped["state"] == "STOPPED"
            return "e" * 64, None

        assert work(worker, "test", allow, stop) == "DISCARDED"
        assert latest()["content_hash"] == "b" * 64
        assert (
            db.execute(
                "SELECT content_hash FROM app.source WHERE id=%s", (admin.source["id"],)
            ).fetchone()[0]
            == admin.source["content_hash"]
        )
        queue(admin, schedule(admin, None))

        def revoke(uri):
            valid(
                api.patch(
                    SOURCES + "/" + admin.source["id"],
                    json=transition(admin.source, "REVOKED"),
                    headers=admin.release,
                ),
                "Source",
            )
            return "e" * 64, None

        assert work(worker, "test", allow, revoke) == "SOURCE_DISABLED"
        assert (
            db.execute(
                "SELECT count(*) FROM app.collection_digest WHERE content_hash=repeat('e',64)"
            ).fetchone()[0]
            == 0
        )
        error(api.post(JOBS, json=schedule(admin), headers=admin.release), 409)


def test_collection_deny_retry_fencing(admin, case, worker):
    allow = {admin.source["uri"]}
    queue(admin, schedule(admin, None))
    assert work(worker, "test", [], lambda uri: pytest.fail("network")) == "POLICY"
    job = queue(admin, schedule(admin))
    with psycopg.connect(
        os.environ["CONTEXT_TEST_DSN"],
        dbname=conninfo_to_dict(case.db.runtime_dsn)["dbname"],
        autocommit=True,
    ) as db:
        claim = worker.execute("SELECT app.take_collection('test')").fetchone()[0]
        assert db.execute("SELECT app.take_collection('test')").fetchone()[0] is None
        db.execute("UPDATE app.collection_job SET lease_until=now() WHERE id=%s", (job["id"],))
        assert work(worker, "test", allow, lambda uri: (None, "TRANSIENT")) == "TRANSIENT"
        assert (
            worker.execute(
                "SELECT app.finish_collection('test',%s,repeat('a',64),NULL)", (claim["lease"],)
            ).fetchone()[0]
            == "DISCARDED"
        )
        assert work(worker, "test", allow) is None
        db.execute("UPDATE app.collection_job SET next_run_at=now() WHERE id=%s", (job["id"],))
        assert work(worker, "test", allow, lambda uri: (None, "TRANSIENT")) == "TRANSIENT"
        assert db.execute(
            "SELECT state,failures,enabled FROM app.collection_job WHERE id=%s", (job["id"],)
        ).fetchone() == ("FAILED", 3, False)
