"""M5 acceptance at the public API with the restricted runtime login and real file formats."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from uuid import uuid4

import psycopg
import pytest

from phisinglenai.inference.bundle import WEIGHT_FILE
from phisinglenai.inference.registry import Registry
from tests.api.test_integration_contract import schema_for
from tests.integration.test_model_replay import register
from tests.integration.test_orchestrator import (
    ANALYZE, BASE, HTML, READ, case, error, identity, ok, request,
)
from tests.model_factory import make

pytest.importorskip("sklearn")
pytest.importorskip("catboost")
MODELS = "/api/v1/admin/models"
PROMOTE = MODELS + "/promote"
ROLLBACK = "/api/v1/admin/rollback"


@pytest.fixture
def pair(tmp_path, case):
    entries = make(tmp_path / "models", "B1"), make(tmp_path / "models", "B3")
    with case.db.owner.connect() as db:
        for entry in entries:
            register(db, entry)
    return entries


def client(case, tmp_path, **kwargs):
    return case.client(use_stub=False, model_root=str(tmp_path / "models"), env="replay", **kwargs)


def test_real_formats_replay_and_revoke(case, pair, tmp_path):
    b1, b3 = pair
    probe = BASE + "/ready"
    with client(case, tmp_path) as api:
        assert isinstance(api.app.state.assessments.predictor, Registry)
        assert api.get(probe).status_code == 200
        body = request(html=HTML)
        first = ok(api.post(ANALYZE, json=body))
        assert first["versions"]["bundle"] == b3.bundle and first["mode"] == "B3"
        assert first["status"] == "OK" and first["xai"]["method"] == "B3_TREE_SHAP"
        assert first["attribution"][0]["evidence_id"] == first["evidence"][0]["id"] == "E01"
        assert first["evidence"][0]["snapshot_id"] == first["xai"]["snapshot_id"]
        assert "components" not in first and "intercept" not in first
        assert first["p2_shadow"] is None and len(first["labels"]) == 7
        assert all(x["state"] == "ABSTAIN" and x["score"] is None for x in first["labels"])
        with case.db.owner.connect() as db:
            db.execute("UPDATE app.model_bundle SET state='REVOKED' WHERE id=%s", (b3.bundle,))
        other = ok(api.post(ANALYZE, json=request(html=HTML)))
        assert other["xai"]["method"] == "B1_REFERENCE" and other["status"] == "DEGRADED"
        assert {e["source"] for e in other["evidence"]} == {"URL"}
        assert other["coverage"]["reason"] == "B3_UNAVAILABLE" and other["versions"]["bundle"] == b1.bundle
        with case.db.owner.connect() as db:
            db.execute("UPDATE app.model_bundle SET state='DRAFT' WHERE id=%s", (b1.bundle,))
        error(api.get(probe), 503)
        error(api.post(ANALYZE, json=request()), 503)
        assert ok(api.post(ANALYZE, json=body)) == first
        assert ok(api.get(READ + first["assessment_id"])) == first
        assert case.counts() == (2, 2, 2)
        assert not case.stub.calls


def test_broken_weights_fall_back_then_fail_without_writing(case, pair, tmp_path):
    b1, b3 = pair
    with client(case, tmp_path) as api:
        for entry in (b3, b1):
            (tmp_path / "models" / entry.bundle / WEIGHT_FILE[entry.mode]).write_bytes(b"broken")
            response = api.post(ANALYZE, json=request(html=HTML))
            if entry == b3:
                result = ok(response)
                assert result["mode"] == "B1" and result["coverage"]["reason"] == "B3_FAILED"
            else:
                error(response, 503)
                assert "broken" not in response.text and str(tmp_path) not in response.text
                error(api.get(BASE + "/ready"), 503)
        assert case.counts() == (1, 1, 1)


def test_production_forbids_research_even_with_approved_db_state(case, pair, tmp_path):
    with case.client(use_stub=False, model_root=str(tmp_path / "models"), env="production") as api:
        assert api.get(BASE + "/health").status_code == 200
        error(api.get(BASE + "/ready"), 503)
        error(api.post(ANALYZE, json=request(html=HTML)), 503)
        assert case.counts() == (0, 0, 0)


@pytest.mark.parametrize("mutation", ["state='REVOKED'", "artifact_uri='changed'"])
def test_bundle_rechecked_before_commit(case, pair, tmp_path, mutation, monkeypatch):
    with client(case, tmp_path) as api:
        registry = api.app.state.assessments.predictor
        score = registry.predict

        def change(item):
            result = score(item)
            with case.db.owner.connect() as db:
                db.execute("UPDATE app.model_bundle SET " + mutation + " WHERE id=%s", (item.deployment.bundle,))
            return result

        monkeypatch.setattr(registry, "predict", change)
        error(api.post(ANALYZE, json=request()), 503)
        assert case.counts() == (0, 0, 0)


def actor(case, identity, role):
    staff = uuid4()
    with case.db.owner.connect() as db:
        db.execute("INSERT INTO app.principal(id,subject) VALUES (%s,%s)", (staff, str(staff)))
        db.execute("INSERT INTO app.role_grant VALUES (%s,%s)", (staff, role))
    return identity[1](staff)


def current(case):
    with case.db.owner.connect() as db:
        return db.execute("""SELECT bundle_id,revision FROM app.deployment
                             WHERE scope='MODEL_B1'""").fetchone()


def update(source, revision, target):
    return dict(scope="MODEL", target_version=f"{target.bundle}@{target.artifact_hash}",
                current_version=f"{source.bundle}@{source.artifact_hash}@{revision}",
                reason="REVIEWED", idempotency_key=str(uuid4()))


def test_list_models_is_redacted_paginated_and_read_only(case, pair, tmp_path, identity):
    with case.db.owner.connect() as db:
        db.execute("""UPDATE app.model_bundle SET metrics='{"coverage":0.8,"recall":1.4,
            "fpr":0.01,"data_card":"https://secret-marker.invalid","token":"secret-marker"}'
            WHERE id=%s""", (pair[0].bundle,))
    with client(case, tmp_path) as api:
        error(api.get(MODELS), 403)
        for role in ("ML_ENGINEER", "AUDITOR"):
            headers = actor(case, identity, role)
            error(api.post(PROMOTE, json=update(pair[0], 0, pair[1]), headers=headers), 403)
            error(api.get(MODELS + "?limit=101", headers=headers), 422)
            error(api.get(MODELS + "?cursor=../", headers=headers), 422)
            seen, params = {}, {"limit": 2}
            while True:
                response = api.get(MODELS, params=params, headers=headers)
                assert response.status_code == 200 and "secret-marker" not in response.text
                assert "manifest.json" not in response.text
                page = response.json()
                schema_for("ModelEntryPage").validate(page)
                for item in page["items"]:
                    assert item["bundle"] not in seen
                    seen[item["bundle"]] = item
                if not page["next_cursor"]:
                    break
                params["cursor"] = page["next_cursor"]
            entry = seen[pair[0].bundle]
            assert entry["metrics"] == dict(coverage=.8, recall=None, fpr=.01)
            assert entry["active_revision"] == current(case)[1]
            assert entry["artifact_hash"] == pair[0].artifact_hash


def test_releaser_cas_idempotent_retry_rollback_and_audit(case, pair, tmp_path, identity):
    first, _ = pair
    second = make(tmp_path / "models", "B1")
    with case.db.owner.connect() as db:
        register(db, second, active=False)
    headers = actor(case, identity, "RELEASER")
    revision = current(case)[1]
    body = update(first, revision, second)
    with client(case, tmp_path) as api, client(case, tmp_path) as peer:
        error(api.post(PROMOTE, json=body), 403)
        error(api.post(ROLLBACK, json=body, headers=headers), 409)
        error(api.post(PROMOTE, json=body | {"reason": "secret-marker"}, headers=headers), 422)
        wrong = update(first, revision, replace(second, artifact_hash="9" * 64))
        error(api.post(PROMOTE, json=wrong, headers=headers), 409)
        stale = update(first, revision + 1, second)
        error(api.post(PROMOTE, json=stale, headers=headers), 409)
        assert api.post(PROMOTE, json=body, headers=headers).json() == {"status": "ok"}
        assert current(case) == (second.bundle, revision + 1)
        assert ok(peer.post(ANALYZE, json=request()))["versions"]["bundle"] == second.bundle
        assert peer.post(PROMOTE, json=body, headers=headers).status_code == 200
        error(api.post(PROMOTE, json=body | {"reason": "QUALITY"}, headers=headers), 409)
        back = update(second, revision + 1, first)
        assert api.post(ROLLBACK, json=back, headers=headers).status_code == 200
        assert peer.post(PROMOTE, json=body, headers=headers).status_code == 200
        assert current(case) == (first.bundle, revision + 2)
        assert ok(peer.post(ANALYZE, json=request()))["versions"]["bundle"] == first.bundle
        with case.db.owner.connect() as db:
            rows = db.execute("""SELECT action, reason, trace_id FROM app.audit_event
                                 WHERE resource='MODEL_B1' AND after_version LIKE %s ORDER BY id""",
                              ("%" + second.bundle + "%",)).fetchall()
            assert len(rows) == 1 and rows[0][:2] == ("MODEL_PROMOTE", "REVIEWED") and rows[0][2]
            assert db.execute("""SELECT count(*) FROM app.audit_event
                                 WHERE action='MODEL_ROLLBACK' AND before_version LIKE %s""",
                              (second.bundle + "%",)).fetchone() == (1,)
            db.execute("UPDATE app.model_bundle SET state='REVOKED' WHERE id=%s", (second.bundle,))
        error(api.post(PROMOTE, json=update(first, revision + 2, second), headers=headers), 409)
        with case.db.runtime.connect() as db, pytest.raises(psycopg.errors.InsufficientPrivilege):
            db.execute("UPDATE app.deployment SET bundle_id=%s WHERE scope='MODEL_B1'", (second.bundle,))


def test_two_releasers_cannot_overwrite_one_another(case, pair, tmp_path, identity):
    candidates = [make(tmp_path / "models", "B1") for _ in range(2)]
    with case.db.owner.connect() as db:
        for candidate in candidates:
            register(db, candidate, active=False)
    revision = current(case)[1]
    with client(case, tmp_path) as api, ThreadPoolExecutor(2) as pool:
        calls = [pool.submit(api.post, PROMOTE, headers=actor(case, identity, "RELEASER"),
                             json=update(pair[0], revision, target)) for target in candidates]
        assert sorted(f.result().status_code for f in calls) == [200, 409]
        assert current(case)[1] == revision + 1


def test_initial_pointer_requires_verified_bytes_and_current_grant(case, tmp_path, identity, monkeypatch):
    root = tmp_path / "models"
    candidate = make(root, "B3")
    staff = uuid4()
    headers = identity[1](staff)
    with case.db.owner.connect() as db:
        db.execute("INSERT INTO app.principal(id,subject) VALUES (%s,%s)", (staff, str(staff)))
        db.execute("INSERT INTO app.role_grant VALUES (%s,'RELEASER')", (staff,))
        register(db, candidate, active=False)
        db.execute("DELETE FROM app.deployment WHERE scope='MODEL_B3'")
    body = update(candidate, 0, candidate) | {"current_version": "NONE@0"}
    with client(case, tmp_path) as api:
        path = root / candidate.artifact_uri
        original = path.read_bytes()
        path.write_bytes(original + b"!")
        error(api.post(PROMOTE, json=body, headers=headers), 409)
        path.write_bytes(original)
        registry = api.app.state.assessments.predictor
        resolve = registry.resolve

        def revoke_while_loading(entry):
            model = resolve(entry)
            with case.db.owner.connect() as db:
                db.execute("DELETE FROM app.role_grant WHERE principal_id=%s", (staff,))
            return model

        with monkeypatch.context() as patch:
            patch.setattr(registry, "resolve", revoke_while_loading)
            error(api.post(PROMOTE, json=body, headers=headers), 403)
        with case.db.owner.connect() as db:
            assert not db.execute("SELECT FROM app.deployment WHERE scope='MODEL_B3'").fetchall()
            db.execute("INSERT INTO app.role_grant VALUES (%s,'RELEASER')", (staff,))
        assert api.post(PROMOTE, json=body, headers=headers).status_code == 200
        with case.db.owner.connect() as db:
            assert db.execute("SELECT bundle_id,revision FROM app.deployment WHERE scope='MODEL_B3'").fetchone() == (
                candidate.bundle, 1)
        assert ok(api.post(ANALYZE, json=request(html=HTML)))["versions"]["bundle"] == candidate.bundle
