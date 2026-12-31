"""Guard the 015 input contract against silent extractor or column changes."""
import hashlib
import json
from pathlib import Path


def test_locked_training_features():
    lock = json.loads(Path("docs/specs/training/003-b1-b3-lock/features.json").read_bytes())
    root = Path("src/phisinglenai/features")
    for filename in ("schema.json", "web.py"):
        content = (root / filename).read_bytes().replace(b"\r\n", b"\n")
        assert hashlib.sha256(content).hexdigest() == lock["sha256"][filename]
    cols = json.loads((root / "schema.json").read_bytes())
    assert len(cols) == len(set(cols)) == 62
    assert lock["groups"] == {"A": cols[:28], "B": cols[28:52], "C": cols[52:]}
    assert "is_https" in lock["groups"]["A"]
    assert lock["B1"]["linear_svc"] == ["host_path_tfidf", "scaled_A"]
    assert lock["B1"]["extra_trees"] == ["A"]
    assert lock["B3"]["catboost"] == ["A", "B", "C"]
    assert lock["sha256"]["web.py"] == json.loads(Path("reports/scale-011.json").read_bytes())["extractor"]
