"""M6. Test the real registry boundary, immutable proof and fail-closed history."""
from copy import deepcopy
from dataclasses import replace
from uuid import UUID, uuid4

import psycopg
import pytest

from phisinglenai.evidence import audit
from phisinglenai.evidence.snapshot import Reading, Snapshot
from tests.api.test_integration_contract import schema_for
from tests.integration.test_model_deployment import client, pair
from tests.integration.test_orchestrator import ANALYZE, HTML, READ, case, error, identity, ok, request

pytest.importorskip("sklearn")
pytest.importorskip("catboost")
from phisinglenai.evidence import explain


def test_rules_have_grounded_refs_outside_top_and_batch_has_separate_snapshots(case, pair, tmp_path):
    html = """<form action="https://different.example"><input type="hidden">
              <input type="password"><input id="otp" value="secret-marker"></form>"""
    body = request(url="https://127.0.0.1:8040/path", html=html, include_explanation=False)
    with client(case, tmp_path) as api:
        response = api.post(ANALYZE + "/batch", json={"items": [body, request(), body]})
        assert response.status_code == 200
        schema_for("Results").validate(response.json())
        full, url, replay = [row["result"] for row in response.json()["results"]]
        assert "secret-marker" not in response.text and "different.example" not in response.text
        assert full == replay and full["xai"]["snapshot_id"] != url["xai"]["snapshot_id"]
        assert len(full["attribution"]) == 1 and len(full["evidence"]) == 6
        # D3 counts the model ranking only. B0 locator-only evidence is not part of its denominator.
        from phisinglenai.observability.queries import grounding
        with case.db.runtime.engine.connect() as conn:
            stats=grounding(conn,[{"id":UUID(full["assessment_id"]),"status":full["status"]}])
            assert stats["signals"]==stats["grounded"]==stats["ranked"]==1
            assert stats["grounding_rate"]==1 and stats["invalid_links"]==0
        assert full["rule_evidence"] == {
            "IP_HOST": "E02", "NON_STANDARD_PORT": "E03", "CROSS_DOMAIN_FORM": "E04",
            "PASSWORD_FIELD": "E05", "OTP_FIELD": "E06",
        }
        assert [e["locator"] for e in full["evidence"]] == [
            "url", "url.hostname", "url.port", "form[1].action", "input[2]", "input[3]"]
        assert full["p2_shadow"] is None and "advice" not in full
        assert url["attribution"][1] == dict(feature="host_path_ngrams", reason="HASHED_GROUP",
                                             evidence_id=None, contribution=-.4)
        assert all(l["score"] is None and not l["evidence_ids"] for l in full["labels"])
        assert case.counts() == (2, 2, 2)


def test_identical_reference_has_no_fabricated_contributions(case, pair, tmp_path):
    with client(case, tmp_path) as api:
        a = ok(api.post(ANALYZE, json=request(url=explain.REFERENCE)))
        assert a["attribution"] == a["evidence"] == [] and a["status"] == "DEGRADED"
        assert a["xai"]["base_value"] == a["xai"]["raw_output"] and not a["xai"]["remainder"]


@pytest.mark.parametrize("failure,reason", [
    ("terms", "ADDITIVITY_FAILED"), ("component", "ADDITIVITY_FAILED"),
    ("timeout", "XAI_TIMEOUT"), ("error", "XAI_UNAVAILABLE"), ("nan", "XAI_UNAVAILABLE"),
])
def test_explainer_failure_keeps_only_valid_observations_and_original_route(
        case, pair, tmp_path, monkeypatch, failure, reason):
    original = explain.decompose

    def broken(*args):
        if failure == "timeout":
            raise TimeoutError()
        if failure == "error":
            raise RuntimeError("secret-marker")
        result = original(*args)
        if failure == "component":
            result.components[0][2][0] += .01
        else:
            result.terms[0] += .01 if failure == "terms" else float("nan")
        return result

    with client(case, tmp_path) as api:
        data = {} if failure == "component" else {"html": HTML}
        clean = ok(api.post(ANALYZE, json=request(**data)))
        monkeypatch.setattr(explain, "decompose", broken)
        body = request(**data)
        response = api.post(ANALYZE, json=body)
        a = ok(response)
        assert "secret-marker" not in response.text
        assert a["status"] == "DEGRADED" and a["xai_unavailable"] == reason
        assert "xai" not in a and "attribution" not in a
        for key in ("mode", "p1", "route", "max_turns", "labels", "versions"):
            assert a[key] == clean[key]
        if reason == "ADDITIVITY_FAILED":
            assert [e["excerpt"] for e in a["evidence"]] == [e["excerpt"] for e in clean["evidence"]]
            assert a["rule_evidence"] == clean["rule_evidence"]
        else:
            assert not a["evidence"] and not a["rule_evidence"]
        with case.db.owner.connect() as db:
            status, code, duration = db.execute("""
                SELECT status, reason_code, duration_ms FROM app.trace_event
                 WHERE trace_id=%s AND stage='evidence_checked'
            """, (a["trace_id"],)).fetchone()
            assert status == "ERROR" and code == reason and duration >= 0
        monkeypatch.setattr(explain, "decompose", original)
        assert ok(api.post(ANALYZE, json=body)) == ok(api.get(READ + a["assessment_id"])) == a
        assert case.counts() == (2, 2, 2)


@pytest.mark.parametrize("failure", ["locator", "score", "wrong_snapshot", "private_excerpt"])
def test_wrong_identity_or_source_aborts_entire_commit(case, pair, tmp_path, monkeypatch, failure):
    if failure == "locator":
        monkeypatch.setattr(Snapshot, "locate", lambda *_: Reading("url", -123))
    elif failure == "private_excerpt":
        monkeypatch.setattr(Reading, "excerpt", lambda *_: "url_length = 1 secret-marker")
    elif failure == "score":
        original = explain.decompose
        monkeypatch.setattr(explain, "decompose", lambda *args: replace(original(*args), score=.123))
    else:
        from phisinglenai.orchestrator import service
        original = service.verify

        def wrong(*args):
            result = original(*args)
            result[-1]["xai"]["snapshot_id"] = str(uuid4())
            return result

        monkeypatch.setattr(service, "verify", wrong)
    with client(case, tmp_path) as api:
        error(api.post(ANALYZE, json=request(html=HTML)), 503)
        assert case.counts() == (0, 0, 0)


def test_same_snapshot_ref_rebinds_each_id_and_rejects_other_user(case, pair, tmp_path):
    with client(case, tmp_path) as api:
        first = ok(api.post(ANALYZE, json=request(html=HTML)))
        sid = first["xai"]["snapshot_id"]
        error(api.get(READ + first["assessment_id"], headers=case.other), 404)
        error(api.post(ANALYZE, json=request(snapshot_ref=sid), headers=case.other), 404)
        second = ok(api.post(ANALYZE, json=request(snapshot_ref=sid, include_explanation=True)))
        assert second["coverage"]["source"] == "SNAPSHOT_REF"
        assert second["xai"]["snapshot_id"] != sid
        assert {e["snapshot_id"] for e in second["evidence"]} == {second["xai"]["snapshot_id"]}
        assert first["attribution"] == second["attribution"] and first["p1"] == second["p1"]
        with case.db.owner.connect() as db:
            row = db.execute("""
                SELECT bool_and(e.source_hash=CASE WHEN e.source='URL' THEN s.input_hash ELSE s.html_hash END),
                       count(DISTINCT e.source)
                  FROM app.evidence e JOIN app.snapshot s ON s.id=e.snapshot_id
                 WHERE e.assessment_id=%s
            """, (second["assessment_id"],)).fetchone()
            assert row == (True, 2)
            with pytest.raises(psycopg.errors.RaiseException), db.transaction():
                db.execute("UPDATE app.assessment_manifest SET xai=NULL WHERE assessment_id=%s",
                           (second["assessment_id"],))
        assert case.counts() == (2, 2, 2)


def test_sealed_proof_rejects_tampering_and_extra_fields(case, pair, tmp_path):
    with client(case, tmp_path) as api:
        a = ok(api.post(ANALYZE, json=request()))
        with case.db.owner.connect() as db:
            record, = db.execute("SELECT xai FROM app.assessment_manifest WHERE assessment_id=%s",
                                 (a["assessment_id"],)).fetchone()
    kwargs = dict(mode=a["mode"], snapshot_id=a["xai"]["snapshot_id"],
                  score=a["p1"]["score"], evidence=a["evidence"], hits=a["rule_hits"])
    public = audit.validate(record, **kwargs)
    assert set(public) == {"xai", "attribution", "rule_evidence"}
    assert len(record["components"]) == 2
    for path, bad in [
        (("xai", "snapshot_id"), str(uuid4())), (("xai", "method"), "B3_TREE_SHAP"),
        (("xai", "class_index"), 0), (("xai", "raw_output"), float("nan")),
        (("attribution", 0, "evidence_id"), "E05"), (("attribution", 1, "reason"), None),
        (("components", "extra_trees", "weight"), .01), (("intercept",), 2.),
        (("attribution",), list(reversed(a["attribution"]))), (("private_url",), "secret-marker"),
    ]:
        value = target = deepcopy(record)
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = bad
        with pytest.raises(ValueError):
            audit.validate(value, **kwargs)
    with pytest.raises(ValueError):
        audit.validate(record, **(kwargs | {"score": .1}))
    for patch in [dict(excerpt="url_length = 1e999"), dict(locator="input[2]"),
                  dict(excerpt="url_length = 1 (1/2)"), dict(snapshot_id=str(uuid4()))]:
        with pytest.raises(ValueError):
            audit.validate(record, **(kwargs | {"evidence": [a["evidence"][0] | patch]}))


def test_b3_timeout_only_explains_the_fallback_vector(case, pair, tmp_path, monkeypatch):
    with client(case, tmp_path) as api:
        registry = api.app.state.assessments.predictor
        original = registry.predict

        def delayed(item):
            if item.deployment.mode == "B3":
                raise TimeoutError()
            return original(item)

        monkeypatch.setattr(registry, "predict", delayed)
        a = ok(api.post(ANALYZE, json=request(html=HTML)))
        assert a["status"] == "DEGRADED" and a["coverage"]["reason"] == "B3_TIMEOUT"
        assert a["mode"] == "B1" and a["xai"]["method"] == "B1_REFERENCE"
        assert a["rule_hits"] == [] and a["rule_evidence"] == {}
        assert {e["source"] for e in a["evidence"]} == {"URL"}


def test_late_worker_never_rewrites_a_committed_score(case, pair, tmp_path, monkeypatch):
    from threading import Event
    from time import monotonic
    from phisinglenai.orchestrator import service

    original = service.verify
    launch = Event()
    release = Event()
    finished = Event()

    def short_budget(provider, item, prediction, html, deadline):
        return original(provider, item, prediction, html, min(deadline, monotonic() + .25))

    def delayed(*args):
        launch.set()
        release.wait(3)
        finished.set()
        raise TimeoutError()

    with client(case, tmp_path) as api:
        monkeypatch.setattr(service, "verify", short_budget)
        monkeypatch.setattr(explain, "decompose", delayed)
        body = request()
        try:
            a = ok(api.post(ANALYZE, json=body))
            assert launch.is_set() and not finished.is_set() and a["xai_unavailable"] == "XAI_TIMEOUT"
        finally:
            release.set()
        assert finished.wait(2)
        assert ok(api.post(ANALYZE, json=body)) == a
        assert case.counts() == (1, 1, 1)
