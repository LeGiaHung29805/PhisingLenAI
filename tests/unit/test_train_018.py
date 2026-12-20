import csv
import json
from pathlib import Path
import runpy
import sys
from types import ModuleType

import numpy as np
import pytest

from phisingml.training.stage_018 import build


def test_kaggle_contract_and_weighting(tmp_path, monkeypatch):
    folder = tmp_path / "job"
    build(folder)
    meta = json.loads((folder / "kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    assert meta["kernel_sources"] == ["thomastedison/phisinglenai-calibration-016"]
    if sys.platform == "win32":
        monkeypatch.setitem(sys.modules, "resource", ModuleType("resource"))
    job = runpy.run_path(str(folder / "train.py"))
    y = np.array([0, 0, 0, 1, 1])
    a = np.zeros((5, 28))
    a[:, 3] = [0, 1, 2, 1, 3]
    a[:, 21] = [0, 1, 0, 1, 1]
    w = job["weights"](y, a)
    assert w.mean() == pytest.approx(1)
    np.testing.assert_allclose(w / w[-1], [6, 6, 1, 1, 1])
    with pytest.raises(ValueError):
        job["weights"](np.array([-1, 0, 1, 1, 1]), a)
    data = list(job["strata"]("fixture", "018", y, a, np.arange(5), y, .5))
    assert sum(row["n"] for row in data) == 5
    assert sum(row["tp"] for row in data) == 2
    assert sum(row["fp"] for row in data) == 0


def test_018_counts_and_thresholds():
    folder = Path("reports/kaggle-018")
    config = json.loads((folder / "hyperparameters.json").read_bytes())
    assert config["run"] == "018" and config["weight"] == 6
    assert config["thresholds"]["b3"] == pytest.approx(.8097757217068369)
    with (folder / "metrics.csv").open() as f:
        rows = {(r["source"], r["model"]): r for r in csv.DictReader(f)}
    assert len(rows) == 7
    for key, r in rows.items():
        assert float(r["b1_threshold"]) == pytest.approx(config["thresholds"]["b1"])
        assert int(r["tp"]) / (int(r["tp"]) + int(r["fn"])) == pytest.approx(float(r["recall"]))
        if key[0] == "rmit":
            assert r["fpr"] == "" and int(r["n"]) == 178
            continue
        fp, tn = int(float(r["fp"])), int(float(r["tn"]))
        assert fp / (fp + tn) == pytest.approx(float(r["fpr"]))
        assert fp + tn + int(r["tp"]) + int(r["fn"]) == int(r["n"])
    for k in ("tp", "fp", "tn", "fn"):
        assert float(rows["pilot", "B3+B1"][k]) == sum(
            float(rows["pilot", m][k]) for m in ("B3", "fallback"))
    assert int(rows["uci", "B1"]["n"]) == 179171
    assert float(rows["validation", "B1"]["fpr"]) < .015
    with (folder / "history.csv").open() as f:
        hist = list(csv.DictReader(f))
    assert len(hist) == 9
    assert {(r["split"], int(r["trees"])) for r in hist} == {
        (s, step) for s in ("train", "calibration", "validation") for step in (64, 200, 400)}
