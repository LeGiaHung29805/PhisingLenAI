import csv
import json
from pathlib import Path

import numpy as np
import pytest

from phisingml.training.calibrate_016 import cap, route, score

ROOT = Path("reports/kaggle-016")


def test_ties_and_fallback_budget():
    y = np.array([1, 1] + [0]*100 + [1, 0])
    full = np.arange(len(y)) < 102
    b1 = np.zeros(len(y))
    b1[-2:] = .8
    b3 = np.array([.95, .85, .85] + [.1]*99)
    assert cap(y, "primary") == 1
    cut, p, t = route(y, full, b1, b3, .8, "primary")
    assert cut == .95
    m = score(y, p, t)
    assert [m[k] for k in ("tp","fp","tn","fn")] == [2,1,100,1]
    assert m["threshold"] is None
    assert cap(np.zeros(200), "primary") == 2
    assert cap(np.zeros(200), "reference") == 2
    with pytest.raises(ValueError):
        route(np.array([1,0,0]), np.array([True,True,False]),
              np.ones(3), np.ones(2), .8, "primary")


def read(file):
    with (ROOT / file).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def test_fixed_bundle_and_data():
    cfg = json.loads((ROOT/"hyperparameters.json").read_bytes())
    assert cfg["replay_ok"] and cfg["seed"] == 42
    assert len(cfg["bundle_sha256"]) == 64
    assert cfg["svm"]["C"] == 4 and cfg["svm"]["class_weight"] is None
    assert cfg["forest"]["n_estimators"] == 400
    original = json.loads(Path("reports/scale-011.json").read_bytes())
    assert cfg["lock"]["hashes"] == {k:v for k,v in original["hashes"].items() if k != "hold011.npy"}
    assert cfg["lock"]["extractor"] == original["extractor"]
    assert cfg["b3"]["original"] == "cc1140f781a8aa0ac45c38434980eceffdca5dceac541a2b08b894380ef4a505"
    assert [cfg["b3_replay"][k] for k in ("tp","fp","tn","fn")] == [485,9,923,126]
    assert (ROOT / "learning_curve.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    history = read("training_history.csv")
    assert len(history) == 9
    for part in ("train","calibration","validation"):
        rows = [r for r in history if r["split"] == part]
        assert [int(r["trees"]) for r in rows] == [64,200,400]
        for r in rows:
            assert int(r["n"]) == original["summary"][part]["n"]
            assert 0 < int(r["svm_iter"]) < 5000
            assert 0 < int(r["logistic_iter"]) < 100


def test_locked_route_counts():
    cfg = json.loads((ROOT/"hyperparameters.json").read_bytes())
    rows = read("metrics.csv")
    assert len(rows) == 10
    for mode in ("primary","reference"):
        parts = {r["split"]:r for r in rows if r["mode"] == mode}
        assert {k:int(v["n"]) for k,v in parts.items()} == {
            "validation":4000,"pilot":1554,"pilot-full":1543,"pilot-fallback":11,"pilot-route":1554}
        for split,r in parts.items():
            tp,fp,tn,fn = (int(r[k]) for k in ("tp","fp","tn","fn"))
            assert tp+fp+tn+fn == int(r["n"])
            assert tp/(tp+fn) == pytest.approx(float(r["recall"]))
            assert fp/(tn+fp) == pytest.approx(float(r["fpr"]))
            for tag in ("b1","b3"):
                assert float(r[tag+"_threshold"]) == cfg["thresholds"][mode][tag]
            if split in ("validation","pilot-full","pilot-route"):
                assert (200*fp < 3*(fp+tn)) if mode=="primary" else (100*fp <= fp+tn)
            if split == "pilot-route":
                assert not r["threshold"]
            else:
                assert r["threshold"] == r[r["model"].lower()+"_threshold"]
        for k in ("tp","fp","tn","fn"):
            assert int(parts["pilot-route"][k]) == sum(int(parts[i][k]) for i in ("pilot-full","pilot-fallback"))
