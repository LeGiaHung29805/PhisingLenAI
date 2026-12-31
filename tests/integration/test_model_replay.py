"""Private acceptance run. Invoked explicitly with M5_REPLAY_ROOT on a disposable database."""
from collections import Counter
import json
from math import fsum
import os
from pathlib import Path
from time import perf_counter
from uuid import uuid4

import pytest

from phisinglenai.assessment.policy import gate
from phisinglenai.features.extractor import snapshot_features
from phisinglenai.features.schema import NAMES
from phisinglenai.inference.bundle import Manifest, digest, load
from phisinglenai.snapshots.normalizer import normalize
from tests.integration.test_orchestrator import ANALYZE, BASE, READ, case, identity, ok, request


def register(db, entry, *, active=True):
    db.execute("""
        INSERT INTO app.model_bundle VALUES (%s,%s,%s,%s,%s,%s,%s,'APPROVED','{}')
    """, (entry.bundle, entry.mode, entry.schema, entry.extractor, entry.calibration,
          entry.artifact_uri, entry.artifact_hash))
    if active:
        db.execute("UPDATE app.deployment SET bundle_id=%s WHERE scope=%s",
                   (entry.bundle, "MODEL_" + entry.mode))


# CI and fresh checkouts collect zero private cases. Their registry tests use synthetic weights.
if os.getenv("M5_REPLAY_ROOT"):
    from tests.integration.test_knowledge import (
        CURRENT, PUBLISH, REVOKE, admin, package, post, prepared, publish, revoke, version,
    )

    def test_run_016(case, admin, identity):
        import numpy as np
        from phisinglenai.inference.b1 import counts
        from scripts.pack_m5_016 import WEIGHTS, CALIBRATION

        doc = package(admin.source)
        doc["questions"] = doc["questions"][:1]
        bank = prepared(admin, doc)
        post(admin, PUBLISH, publish(bank, version(admin)))
        root = Path(os.environ["M5_REPLAY_ROOT"])
        refs = json.loads((root / "reference.json").read_bytes())
        assert len(refs) == 12 and digest((root / "calibration.json").read_bytes()) == CALIBRATION
        results = {}
        for mode in ("B1", "B3"):
            blob = (root / f"run016-{mode}" / "manifest.json").read_bytes()
            manifest = Manifest.model_validate_json(blob)
            assert manifest.weights_sha256 == WEIGHTS[mode] and manifest.status == "RESEARCH_ONLY"
            entry = manifest.identity(digest(blob))
            with case.db.owner.connect() as db:
                register(db, entry)
            with pytest.raises(ValueError):
                load(root, entry, "production")
            model = load(root, entry, "replay")
            errors = []
            for ref in refs:
                url = normalize(ref["url"]).canonical
                full = mode == "B3"
                values, _ = snapshot_features(url, ref["html"] if full else None)
                numeric = np.asarray(list(values.values()), dtype=np.float32)
                np.testing.assert_array_equal(numeric, ref["features"][:len(numeric)])
                if full:
                    assert abs(model.model.raw(numeric) - ref["raw"]) < 1e-12
                else:
                    row, scaled = model.model.vector(counts(url), numeric)
                    np.testing.assert_array_equal(row.indices, ref["indices"])
                    np.testing.assert_array_equal(row.data, ref["tfidf"])
                    np.testing.assert_array_equal(scaled, ref["scaled"])
                    np.testing.assert_allclose(model.model.margins(counts(url), numeric), ref["margins"],
                                               rtol=0, atol=1e-12)
                score = model.score(url, values)
                expected = ref[mode.lower()]
                assert (score >= manifest.threshold) == (expected >= manifest.threshold)
                errors.append(abs(score - expected))
            assert max(errors) < 1e-12
            results[mode] = dict(parity_max=max(errors), artifact_hash=entry.artifact_hash)

        with case.client(use_stub=False, env="replay", model_root=str(root),
                         requests_per_minute=200) as client:
            assert client.get(BASE + "/ready").status_code == 200
            originals = []
            for mode, summary in results.items():
                timings, errors, residuals = [], [], []
                counts_by_type = Counter()
                for ref in refs:
                    body = request(url=ref["url"])
                    if mode == "B3":
                        body["html"] = ref["html"]
                    start = perf_counter()
                    response = client.post(ANALYZE, json=body)
                    timings.append((perf_counter() - start) * 1000)
                    result = ok(response)
                    # Six run016 rows contain only text or home navigation. Keep the
                    # raw 62-feature parity check above independent of HTTP routing.
                    fallback = mode == "B3" and ref["html"].startswith(("<p>", "<title>"))
                    actual = "B1" if fallback else mode
                    if fallback:
                        assert result["coverage"]["reason"] == "HTML_INSUFFICIENT"
                        counts_by_type["fallback"] += 1
                    assert result["mode"] == actual and result["versions"]["bundle"] == f"run016-{actual}"
                    assert result["versions"]["kb"] == bank["id"]
                    assert result["versions"]["questions"] == bank["question_version"]
                    evidence, chart, top = result["evidence"], result["xai"], result["attribution"]
                    assert result["status"] == ("OK" if evidence and not fallback else "DEGRADED")
                    assert chart["method"] == ("B1_REFERENCE" if actual == "B1" else "B3_TREE_SHAP")
                    changes = [t["contribution"] for t in top]
                    assert list(map(abs, changes)) == sorted(map(abs, changes), reverse=True)
                    residuals.append(abs(fsum([chart["base_value"], *changes, chart["remainder"]])
                                         - chart["raw_output"]))
                    assert residuals[-1] < 0.001
                    links = [t["evidence_id"] for t in top if t["evidence_id"]]
                    assert links == [e["id"] for e in evidence[:len(links)]]
                    assert set(links).union(result["rule_evidence"].values()) == {e["id"] for e in evidence}
                    assert set(result["rule_evidence"]) == set(result["rule_hits"])
                    for index, observed in enumerate(evidence, 1):
                        name, number = observed["excerpt"].split(" = ")
                        expected_value = ref["features"][NAMES.index(name)]
                        assert observed["id"] == f"E{index:02}" and observed["locator"]
                        assert float(number.split()[0]) == pytest.approx(expected_value, rel=1e-6, abs=1e-8)
                    counts_by_type["verified"] += len(evidence)
                    counts_by_type["rules"] += len(result["rule_hits"])
                    assert all(e["snapshot_id"] == chart["snapshot_id"] for e in evidence)
                    counts_by_type.update(t["reason"] or "linked" for t in top)
                    counts_by_type["terms"] += len(top)
                    counts_by_type["with_evidence"] += bool(evidence)
                    if result["p1"]["level"] in ("HIGH", "CRITICAL"):
                        counts_by_type["alerts"] += 1
                        counts_by_type["grounded_alerts"] += bool(evidence)
                        counts_by_type["alerts_with_linked_term"] += bool(links)
                    assert all(label["state"] == "ABSTAIN" for label in result["labels"])
                    expected = ref[actual.lower()]
                    errors.append(abs(result["p1"]["score"] - expected))
                    assert (result["p1"]["level"], result["route"], result["max_turns"]) == gate(expected)
                    assert ok(client.post(ANALYZE, json=body)) == result
                    assert ok(client.get(READ + result["assessment_id"])) == result
                    originals.append(result)
                    with case.db.owner.connect() as db:
                        row = db.execute("""SELECT artifact_hash,versions,xai FROM app.assessment_manifest
                                            WHERE assessment_id=%s""", (result["assessment_id"],)).fetchone()
                        assert row[:2] == (results[actual]["artifact_hash"], result["versions"])
                        assert row[2]["xai"] == chart and row[2]["attribution"] == top
                        assert len(row[2]["components"]) == (2 if actual == "B1" else 0)
                assert counts_by_type["fallback"] == (0 if mode == "B1" else 6)
                assert counts_by_type["alerts_with_linked_term"] == counts_by_type["alerts"] > 0
                assert counts_by_type["with_evidence"] == 11
                assert counts_by_type["linked"] == (44 if mode == "B1" else 46)
                assert counts_by_type["verified"] == (44 if mode == "B1" else 54)
                assert max(errors) <= 1e-6
                summary.update(counts_by_type, max_residual=max(residuals),
                               http_max=max(errors), p95_ms=float(np.percentile(timings, 95)), n=len(errors))
            assert case.counts() == (24, 24, 24)
            # M9 uses a synthetic confirmed code only on eligible routes.
            # The real score, label and XAI must remain byte-for-byte comparable.
            matched = Counter()
            for original in originals:
                aid = original["assessment_id"]
                response = client.post(BASE + "/verify/start", json=dict(
                    assessment_id=aid, idempotency_key=str(uuid4()), deep_check=True))
                assert response.status_code == 200
                session = response.json()
                if original["route"] == "VERIFY":
                    path = READ + aid + "/sessions/" + session["session_id"] + "/context"
                    proposal = client.post(path+"/proposals", json=dict(
                        revision=0, idempotency_key=str(uuid4()), topic="CHAT", code="URGENT", object_key="A"))
                    assert proposal.status_code == 201
                    confirmed = client.post(path+"/confirm", json=dict(
                        revision=0, request_id=str(uuid4()), proposal_id=proposal.json()["proposal_id"]))
                    assert confirmed.status_code == 200
                    session = ok(client.get(READ+aid))["session"]
                    assert session["lookup"] == "MATCH" and session["advice_mode"] == "TEMPLATE"
                    assert session["citations"] == ["ITEM:"+bank["id"]+":guard"]
                    matched[original["mode"]] += 1
                elif original["max_turns"]:
                    assert session["state"] == "ACTIVE"
                    response = client.post(BASE + "/verify/answer", json=dict(
                        session_id=session["session_id"], session_version=0,
                        question_id=session["pending_question_id"], answer="UNKNOWN",
                        idempotency_key=str(uuid4())))
                    assert response.status_code == 200
                    session = response.json()
                    assert session["state"] == "COMPLETED"
                else:
                    assert session["stop_reason"] == "EXPLAIN_ONLY"
                assert session["p2_shadow"] is None
                assert ok(client.get(READ+aid)) == dict(original, session=session)
            assert matched == {"B1": 6, "B3": 2}
            assert case.counts()[:2] == (24, 24)
            with case.db.owner.connect() as db:
                assert not db.execute("SELECT 1 FROM app.llm_reservation").fetchone()
            post(admin, REVOKE, revoke(bank, version(admin)), "RevokeReceipt")
            assert client.get(CURRENT).status_code == client.get(BASE+"/ready").status_code == 503
            for original in originals:
                restored = ok(client.get(READ + original["assessment_id"]))
                session = restored.pop("session")
                assert session["stop_reason"] == "SOURCE_UNAVAILABLE"
                assert session["lookup"] == "REVOKED" and session["citations"] == []
                assert restored == original
            _check_m11(case, identity, client, originals)
        print("M5_REAL", json.dumps(results, sort_keys=True))


    def _check_m11(case, identity, client, originals):
        """Reconcile the synthetic replay through support views even after KB revocation."""
        from phisinglenai.observability.audit import issue_ticket
        from tests.integration.test_operations import ADMIN, LIST, MON, ok as checked, window
        from tests.integration.test_trace_detail import grant

        actor, headers = grant(case, identity, "SUPPORT")
        with case.db.owner.engine.begin() as conn:
            key = issue_ticket(conn, actor=actor, role="SUPPORT", env="replay",
                               purpose="INCIDENT", minutes=20)
        headers["X-Ticket-Ref"] = str(key)
        query = window()
        health = checked(client.get(MON + "/summary", params=query, headers=headers))
        assert health["assessments"] == health["ranked"] == len(originals) == 24
        assert health["url_only"] == health["full_requests"] == 12
        assert health["invalid_links"] == health["xai_unavailable"] == 0
        assert health["signals"] == sum(len(item["attribution"]) for item in originals)
        assert health["grounded"] == 44 + 46
        for mode, count in (("B1", 18), ("B3", 6)):
            terms = [term for row in originals if row["mode"] == mode for term in row["attribution"]]
            linked = sum(bool(term["evidence_id"]) for term in terms)
            sliced = checked(client.get(MON + "/summary", params={**query, "mode": mode},
                                        headers=headers))
            assert sliced["assessments"] == count and sliced["ingress"] is None
            assert (sliced["grounded"], sliced["signals"]) == (linked, len(terms))
        ingress = health["ingress"]
        assert ingress["expected"] == ingress["complete"] > 24
        assert ingress["unregistered"] == 0
        ops = checked(client.get(ADMIN + "/agentops", params=query, headers=headers))
        assert ops["n"] == ops["zero"] == 24
        assert ops["sent"] == ops["reserved"] == 0
        assert ops["context"]["proposed"] == ops["context"]["accepted"] == 8
        assert ops["context"]["missing"] == ops["context"]["write_failures"] == 0
        assert sum(x["n"] for x in ops["advice"] if x["code"] == "TEMPLATE") == 8
        assert sum(x["n"] for x in ops["lookup"] if x["code"] == "MATCH") == 8
        for original in originals:
            detail = checked(client.get(LIST + "/" + original["trace_id"], headers=headers))
            attempt = detail["attempt"]
            assert attempt["complete"] and attempt["trace_id"] == original["trace_id"]
            for field in ("kb", "questions", "bundle"):
                assert attempt["versions"][field] == original["versions"][field]
            assert not detail["llm_calls"]
        if directory := os.getenv("M11_EVIDENCE_DIR"):
            # Aggregates only. The local run must not publish model or request data.
            evidence = dict(
                scenario="run016", mode="RESEARCH_ONLY", synthetic_pairs=12,
                assessments=health["assessments"], checked_traces=len(originals),
                ingress={key: ingress[key] for key in ("expected", "complete", "unregistered")},
                grounded=health["grounded"], signals=health["signals"],
                invalid_links=health["invalid_links"], context=ops["context"],
                advice=ops["advice"], lookup=ops["lookup"], rereads=ops["rereads"],
                zero=ops["zero"], reserved=ops["reserved"], sent=ops["sent"],
            )
            folder = Path(directory)
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "replay-016.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf8")
