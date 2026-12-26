import json
from hashlib import sha256

import numpy as np
import pytest

from phisingml.training import nested_083 as nested
from phisingml.training.leakage_guard import LeakageError


def test_strict_fpr_and_ties():
    y = np.r_[np.zeros(200, int), 1, 1]
    p = np.r_[np.full(3, 0.8), np.zeros(197), 0.8, 0.9]
    f = np.ones(len(y), bool)
    scores = nested.routes83(p, p, f)
    cuts, caps, fp = nested.tune83(y, f, scores)
    assert set(caps.values()) == {2}  # 3/200 is exactly 1.5% and prohibited
    assert set(cuts.values()) == {0.9}
    assert fp == 0


def test_fallback_exhausts_budget():
    y = np.r_[np.zeros(100, int), 1, 1]
    f = np.arange(len(y)) != 0
    p = np.r_[0.99, 0.69, np.full(98, 0.1), 0.9, 0.7]
    q = np.r_[np.nan, 0.99, np.full(98, 0.1), 0.9, 0.7]
    scores = nested.routes83(p, q, f)
    cuts, caps, fp = nested.tune83(y, f, scores)
    d = nested.decisions83(scores, f, cuts)
    assert fp == caps["W50"] == 1
    assert cuts == {"B1": 0.7, "B3": 0.7, "W50": 0.9}
    assert d["W50"][0] and not d["B3"][0]
    assert d["W50"][y == 0].sum() == 1
    assert d["B1"].sum() == 3 and d["W50"].sum() == 2


def test_no_feasible_positive_and_missing_class():
    y = np.array([0, 1])
    f = np.ones(2, bool)
    p = np.ones(2)
    scores = nested.routes83(p, p, f)
    cuts, _, _ = nested.tune83(y, f, scores)
    assert min(cuts.values()) > 1
    assert not nested.decisions83(scores, f, cuts)["W50"].any()
    with pytest.raises(LeakageError):
        nested.limit83(y[:1])
    with pytest.raises(LeakageError):
        nested.routes83(p, p, ~f)


def test_seal_before_held(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    rows = {r: [(r, "g"+r)] for r in nested.ROLES}
    proof = nested.check_split(rows, seed=47, fold=1, grouping="bridge",
                               revision="fixture", expected_ids=rows)
    files = {name: tmp_path / name for name in ("B1", "B3", "cal1", "cal3")}
    for name, path in files.items():
        path.write_bytes(name.encode())
    monkeypatch.setattr(nested, "digest", lambda p: sha256(p.read_bytes()).hexdigest(), raising=False)
    pins = {}
    cuts = dict(B1=0.4, B3=0.5, W50=0.6)
    nested.seal83(proof, nested.hashes83(files), cuts, {}, pins, "47-1")
    assert pins == json.loads((tmp_path / "pins.jsonl").read_text())["pins"]
    result = nested.verify83(proof, files, cuts, pins)
    assert result["W50"]["fallback_pin"] == pins["B1"]
    with pytest.raises(LeakageError):
        nested.verify83(proof, files, dict(cuts, W50=0.61), pins)
    files["cal3"].write_bytes(b"changed")
    with pytest.raises(LeakageError):
        nested.verify83(proof, files, cuts, pins)


@pytest.mark.parametrize("seed", (47, 147, 247, 347, 447))
def test_random_scores_respect_strict_cap(seed):
    rng = np.random.default_rng(seed)
    y = rng.integers(0, 2, 1060)
    f = rng.random(len(y)) > 0.1
    p, q = rng.random((2, len(y))).round(2)
    q[~f] = np.nan
    scores = nested.routes83(p, q, f)
    cuts, _, _ = nested.tune83(y, f, scores)
    ds = nested.decisions83(scores, f, cuts)
    for key, d in ds.items():
        valid = f if key == "B3" else np.ones(len(y), bool)
        assert 1000*d[y == 0].sum() < 15*((y == 0) & valid).sum()
    np.testing.assert_array_equal(ds["B1"][~f], ds["W50"][~f])


def test_kaggle_083_evidence(monkeypatch):
    from phisingml.training import report_083

    monkeypatch.setattr(report_083.sys, "argv", ["report_083", "--check"])
    report_083.main()
