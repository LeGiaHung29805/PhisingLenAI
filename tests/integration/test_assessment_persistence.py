"""M3 Gate 1 normalized storage, release fencing, least privileges and legacy upgrade."""
from datetime import UTC, datetime, timedelta
import os
from uuid import UUID, uuid4

import psycopg
from psycopg.conninfo import conninfo_to_dict, make_conninfo
import pytest

from phisinglenai.api.dependencies import Principal
from phisinglenai.api.errors import Failure
from phisinglenai.api.settings import Settings
from phisinglenai.assessment.service import (
    SnapshotRecord, read_assessment, save_assessment, select_deployment,
)
from phisinglenai.observability.service import Telemetry
from phisinglenai.persistence import Database
from phisinglenai.verification.cleanup import sweep
from phisinglenai.persistence.grants import grant_runtime
from phisinglenai.persistence.idempotency import claim, complete
from tests.api.test_context import scenario  # noqa: F401
from tests.integration.test_database import cluster, disposable_database, pg_tool, upgrade  # noqa: F401


@pytest.fixture
def candidate(scenario, access_db):
    _, _, _, _, owner, release = scenario
    with access_db.owner.connect() as db:
        db.execute("UPDATE app.model_bundle SET state='APPROVED',artifact_hash=repeat('a',64) WHERE id='fixture'")
        db.execute("INSERT INTO app.question VALUES (%s,'Q1','CTX_R01','test','test',0.5)", (release,))
        db.execute("""INSERT INTO app.deployment(scope,bundle_id) VALUES ('MODEL_B1','fixture')
                      ON CONFLICT (scope) DO UPDATE SET bundle_id=EXCLUDED.bundle_id""")
        db.execute("""INSERT INTO app.deployment(scope,release_id) VALUES ('KNOWLEDGE',%s)
                      ON CONFLICT (scope) DO UPDATE SET release_id=EXCLUDED.release_id""", (release,))
    engine = access_db.runtime.engine
    with engine.begin() as conn:
        deployment = select_deployment(conn, "B1")
        assert select_deployment(conn, "B3") is None
        assert select_deployment(conn, "B2") is None
    trace = Telemetry(engine).start("analyze")
    ticket = claim(engine, Settings(env="test"), Principal(owner, "USER"),
                   "analyze", str(uuid4()), {"example": 1}, trace)
    snapshot = SnapshotRecord(uuid4(), "fixture", "example.test", "a" * 64, None, "v1",
                              datetime.now(UTC) + timedelta(days=1))
    result = {
        "assessment_id": str(uuid4()), "trace_id": str(trace.trace_id),
        "status": "OK", "mode": "B1", "versions": deployment.versions("taxonomy", "policy"),
        "coverage": {"url": True, "dom": False, "text": False, "reason": "URL_ONLY"},
        "p1": {"score": 0.5, "level": "MEDIUM"}, "p2_shadow": None,
        "route": "VERIFY", "max_turns": 3, "rule_hits": ["IP_HOST"],
        "evidence": [{"id": f"E0{i}", "source": "URL", "locator": "url",
                      "excerpt": f"feature_{i} = 1", "snapshot_id": str(snapshot.id)}
                     for i in (1, 2)],
        "labels": [
            {"id": "T01", "state": "SUSPECTED", "model": "model-v1", "score": 0.7,
             "threshold": 0.6, "evidence_ids": ["E02", "E01"]},
            {"id": "T02", "state": "BELOW_THRESHOLD", "model": "model-v2", "score": 0.1,
             "threshold": 0.3, "evidence_ids": ["E01"]},
            *[{"id": f"T0{i}", "state": "ABSTAIN", "model": "UNAVAILABLE",
               "score": None, "threshold": None, "evidence_ids": []} for i in range(3, 8)],
        ],
    }
    return dict(claim=ticket, deployment=deployment, snapshot=snapshot, trace=trace,
                result=result, reasons=["LABEL_UNAVAILABLE"])


def commit(access_db, candidate):
    return complete(access_db.runtime.engine, candidate["claim"],
                    lambda conn: save_assessment(conn, **candidate), candidate["trace"])


def test_legacy_read_cannot_guess_unrecorded_versions(access_db, scenario):
    _, _, _, aid, owner, _ = scenario
    with access_db.runtime.engine.begin() as conn, pytest.raises(Failure) as unavailable:
        read_assessment(conn, Principal(owner, "USER"), aid)
    assert unavailable.value.status == 503


def test_roundtrip_pins_order_owner_and_original_versions(access_db, candidate):
    aid = commit(access_db, candidate)
    owner = candidate["claim"].principal
    other = uuid4()
    with access_db.owner.connect() as db:
        db.execute("UPDATE app.model_bundle SET state='REVOKED' WHERE id='fixture'")
        db.execute("INSERT INTO app.principal(id,subject) VALUES (%s,%s)", (other, str(other)))
        db.execute("INSERT INTO app.role_grant VALUES (%s,'USER')", (other,))
        assert db.execute("""SELECT claim_generation, reasons FROM app.assessment_manifest
                             WHERE assessment_id=%s""", (aid,)).fetchone() == (
            candidate["claim"].generation, ["LABEL_UNAVAILABLE"])
        assert db.execute("""SELECT trace_id FROM app.trace_event
                            WHERE stage='assessment_committed' AND assessment_id=%s""",
                          (aid,)).fetchall() == [(candidate["trace"].trace_id,)]
    with access_db.runtime.engine.begin() as conn:
        assert select_deployment(conn, "B1") is None
        assert read_assessment(conn, owner, aid) == candidate["result"]
        for actor, status in ((Principal(other, "USER"), 404), (Principal(owner.id, "AUDITOR"), 403)):
            with pytest.raises(Failure) as denied:
                read_assessment(conn, actor, aid)
            assert denied.value.status == status


@pytest.mark.parametrize("change", [
    "UPDATE app.model_bundle SET state='REVOKED'",
    "UPDATE app.model_bundle SET artifact_hash=repeat('c',64)",
    "UPDATE app.deployment SET revision=revision+1 WHERE scope='MODEL_B1'",
    "UPDATE app.deployment SET revision=revision+1 WHERE scope='KNOWLEDGE'",
    "UPDATE app.knowledge_release SET state='REVOKED'",
    "UPDATE app.knowledge_release SET valid_until=now()",
    "UPDATE app.knowledge_item SET revoked_at=now()",
    "UPDATE app.question SET prompt=' '",
])
def test_deployment_change_rolls_back_every_write_and_marker(access_db, candidate, change):
    with access_db.owner.connect() as db:
        db.execute(change)
    with pytest.raises(Failure) as stale:
        commit(access_db, candidate)
    assert stale.value.status == 503
    with access_db.owner.connect() as db:
        aid = UUID(candidate["result"]["assessment_id"])
        assert not db.execute("SELECT 1 FROM app.assessment WHERE id=%s", (aid,)).fetchall()
        assert not db.execute("SELECT 1 FROM app.snapshot WHERE id=%s",
                              (candidate["snapshot"].id,)).fetchall()
        assert not db.execute("SELECT 1 FROM app.trace_event WHERE assessment_id=%s", (aid,)).fetchall()
        assert db.execute("SELECT status FROM app.idempotency WHERE generation=%s",
                          (candidate["claim"].generation,)).fetchone() == ("PENDING",)


@pytest.mark.parametrize("corrupt", [
    lambda dto: dto["labels"].pop(),
    lambda dto: dto["labels"][0].update(evidence_ids=["E03"]),
    lambda dto: dto["labels"][0].update(evidence_ids=[]),
    lambda dto: dto["labels"][0].update(score=0.1),
    lambda dto: dto["evidence"][1].update(source="HTML"),
    lambda dto: dto["evidence"][0].update(id="E01.5"),
    lambda dto: dto["evidence"][0].update(snapshot_id=str(uuid4())),
    lambda dto: dto["versions"].update(kb="different-release"),
    lambda dto: dto["p1"].update(score=float("nan")),
    lambda dto: dto.update(raw_input="unexpected"),
])
def test_invalid_dto_cannot_be_saved(access_db, candidate, corrupt):
    corrupt(candidate["result"])
    with pytest.raises(Failure) as malformed:
        commit(access_db, candidate)
    assert malformed.value.status == 503


def test_runtime_can_lock_but_cannot_mutate(access_db, candidate):
    aid = commit(access_db, candidate)
    with access_db.runtime.connect() as db:
        db.execute("SELECT id FROM app.snapshot FOR SHARE")
        with pytest.raises(psycopg.errors.RaiseException), db.transaction():
            db.execute("""INSERT INTO app.evidence VALUES
                          (%s,%s,'E03','URL','url','test',repeat('a',64))""",
                       (aid, candidate["snapshot"].id))
        with pytest.raises(psycopg.errors.RaiseException), db.transaction():
            db.execute("INSERT INTO app.label_evidence VALUES (%s,'T02','E02',1)", (aid,))
        for statement in (
            "UPDATE app.model_bundle SET state='APPROVED'",
            "UPDATE app.deployment SET revision=0",
            "UPDATE app.snapshot SET object_uri=NULL",
            "UPDATE app.assessment SET p1=0",
            "UPDATE app.assessment_manifest SET status='OK'",
            "DELETE FROM app.label_evidence",
        ):
            with pytest.raises(psycopg.errors.InsufficientPrivilege), db.transaction():
                db.execute(statement)
        for table, column in (("snapshot", "id"), ("model_bundle", "id"), ("question", "id"),
                              ("deployment", "scope")):
            with pytest.raises(psycopg.errors.RaiseException), db.transaction():
                db.execute(f"UPDATE app.{table} SET {column}={column}")


class TestUpgrade:
    @pytest.fixture
    def legacy(self, cluster):
        with disposable_database(cluster) as dsn:
            upgrade(dsn, "0003")
            yield dsn

    @pytest.fixture
    def database(self, legacy):
        return lambda: psycopg.connect(legacy)

    def test_preserve_pre_m3_rows_and_allow_only_expired_cleanup(self, legacy, scenario):
        _, _, _, aid, owner, _ = scenario
        with psycopg.connect(legacy) as db:
            db.execute("""INSERT INTO app.predicted_label
                          VALUES (%s,'T01','ABSTAIN',NULL,NULL,'old')""", (aid,))
            db.execute("""UPDATE app.snapshot SET object_uri='private/old',
                          captured_at=now()-interval '2 days', expires_at=now()-interval '1 day'""")
        upgrade(legacy, "0004")
        with psycopg.connect(legacy) as db:
            assert db.execute("SELECT owner_id FROM app.assessment WHERE id=%s", (aid,)).fetchone() == (owner,)
            assert db.execute("SELECT taxonomy, model FROM app.predicted_label").fetchall() == [("old", None)]
            assert db.execute("SELECT count(*) FROM app.assessment_manifest").fetchone() == (0,)
            for mutation in ("input_hash=repeat('a',64)", "expires_at=now()+interval '1 day'"):
                with pytest.raises(psycopg.errors.RaiseException), db.transaction():
                    db.execute(f"UPDATE app.snapshot SET object_uri=NULL, {mutation}")
            assert db.execute("UPDATE app.snapshot SET object_uri=NULL").rowcount == 1
            assert db.execute("SELECT object_uri FROM app.snapshot").fetchone() == (None,)


def with_proof(candidate):
    # P1 = sigmoid(0). Preserve the decomposition and the separate rule on restore.
    dto = candidate["result"]
    dto["evidence"][0]["excerpt"] = "url_length = 18"
    dto["evidence"][1].update(excerpt="has_raw_ip_host = 1", locator="url.hostname")
    chart = dict(version="snapshot-xai-v1", method="B1_REFERENCE", output_space="LOGISTIC_MARGIN",
                 class_index=1, snapshot_id=str(candidate["snapshot"].id), base_value=-.25,
                 raw_output=0., remainder=0.)
    top = [dict(feature="url_length", contribution=.25, evidence_id="E01", reason=None)]
    parts = {
        "linear_svc": dict(base_value=-.5, raw_output=-.25, remainder=0., top=[.25], weight=1.),
        "extra_trees": dict(base_value=.25, raw_output=.25, remainder=0., top=[0.], weight=1.),
    }
    candidate["explanation"] = dict(xai=chart, attribution=top, components=parts, intercept=0., slope=None)
    return dto | dict(xai=chart, attribution=top, rule_evidence={"IP_HOST": "E02"})


@pytest.mark.parametrize("has_xai", [False, True])
def test_restore_recovers_frozen_assessment_and_replay_key(cluster, access_db, candidate, has_xai):
    tools = os.getenv("PG_TEST_BIN") or os.getenv("PG_TEST_CONTAINER")
    if os.getenv("GITHUB_ACTIONS") and not tools:
        pytest.fail("CI must restore a logical dump using matching PostgreSQL tools")
    expected = with_proof(candidate) if has_xai else candidate["result"]
    aid = commit(access_db, candidate)
    ticket = candidate["claim"]
    sid, event = uuid4(), uuid4()
    # Independent tombstone of an already physically deleted session.
    with access_db.owner.connect() as db:
        db.execute("""INSERT INTO app.context_outbox(event_id,session_id,revision,kind)
                   VALUES (%s,%s,4,'PURGE')""", (event, sid))
    info = conninfo_to_dict(access_db.runtime_dsn)
    origin = make_conninfo(cluster, dbname=info["dbname"])
    # Disconnect both pools for a physical clone on local embedded PostgreSQL.
    # dispose() creates fresh pools when the next test checks out a connection.
    access_db.owner.close()
    access_db.runtime.close()
    with disposable_database(cluster, template=None if tools else info["dbname"]) as restored:
        if tools:
            dump = pg_tool(origin, "pg_dump", ["--format=custom", "--no-acl"])
            pg_tool(restored, "pg_restore", ["--no-owner", "--exit-on-error"], dump)
        upgrade(restored, "head")
        with psycopg.connect(restored) as db:
            grant_runtime(db, info["user"])
            assert db.execute("SELECT version_num FROM public.alembic_version").fetchone() == ("0008",)
            assert db.execute("SELECT to_regclass('app.model_change') IS NOT NULL").fetchone() == (True,)
            assert sweep(db)["applied"] >= 1
            assert db.execute("SELECT event_id,purged FROM app.context_watermark WHERE session_id=%s",
                              (sid,)).fetchone() == (event, True)
            assert sweep(db)["applied"] == 0
            assert db.execute("""SELECT resource_id FROM app.idempotency
                              WHERE owner_id=%s AND key=%s AND status='COMPLETE'""",
                              (ticket.principal.id, ticket.key)).fetchone() == (aid,)
            assert db.execute("""SELECT trace_id FROM app.trace_event
                              WHERE assessment_id=%s AND stage='assessment_committed'""",
                              (aid,)).fetchall() == [(candidate["trace"].trace_id,)]
            with pytest.raises(psycopg.errors.RaiseException), db.transaction():
                db.execute("UPDATE app.assessment_manifest SET reasons='{}' WHERE assessment_id=%s", (aid,))
        runtime = Database(make_conninfo(access_db.runtime_dsn, dbname=conninfo_to_dict(restored)["dbname"]))
        try:
            with runtime.engine.begin() as conn:
                assert read_assessment(conn, ticket.principal, aid) == expected
        finally:
            runtime.close()
