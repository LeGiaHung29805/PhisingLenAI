"""Private acceptance run. Invoked explicitly with M5_REPLAY_ROOT on a disposable database."""
import json
import os
from pathlib import Path
from time import perf_counter

import pytest

from phisinglenai.assessment.policy import gate
from phisinglenai.features.extractor import snapshot_features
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
    def test_run_016(case):
        import numpy as np
        from phisinglenai.inference.b1 import counts
        from scripts.pack_m5_016 import WEIGHTS, CALIBRATION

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
            for mode, summary in results.items():
                timings, errors = [], []
                for ref in refs:
                    body = request(url=ref["url"])
                    if mode == "B3":
                        body["html"] = ref["html"]
                    start = perf_counter()
                    result = ok(client.post(ANALYZE, json=body))
                    timings.append((perf_counter() - start) * 1000)
                    assert result["mode"] == mode and result["versions"]["bundle"] == f"run016-{mode}"
                    assert result["status"] == "DEGRADED" and not result["evidence"]
                    assert all(label["state"] == "ABSTAIN" for label in result["labels"])
                    expected = ref[mode.lower()]
                    errors.append(abs(result["p1"]["score"] - expected))
                    assert (result["p1"]["level"], result["route"], result["max_turns"]) == gate(expected)
                    assert ok(client.post(ANALYZE, json=body)) == result
                    assert ok(client.get(READ + result["assessment_id"])) == result
                    with case.db.owner.connect() as db:
                        row = db.execute("""SELECT artifact_hash,versions FROM app.assessment_manifest
                                            WHERE assessment_id=%s""", (result["assessment_id"],)).fetchone()
                        assert row == (summary["artifact_hash"], result["versions"])
                assert max(errors) <= 1e-6
                summary.update(http_max=max(errors), p95_ms=float(np.percentile(timings, 95)), n=len(errors))
            assert case.counts() == (24, 24, 24)
        print("M5_REAL", json.dumps(results, sort_keys=True))
