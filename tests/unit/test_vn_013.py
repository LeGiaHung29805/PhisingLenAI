import csv
import json
from pathlib import Path

import pytest

from phisingml.training.stage_vn_013 import build


ROOT = Path("reports/kaggle-013")


def rows(name):
    with (ROOT / name).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def test_job_and_source_lock(tmp_path):
    build(tmp_path / "job")
    meta = json.loads((tmp_path / "job/kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    assert meta["dataset_sources"] == ["thomastedison/phisinglenai-vn-012"]
    script = (tmp_path / "job/train.py").read_text()
    assert "from phisingml" not in script and "from eval." not in script
    cfg = json.loads((ROOT / "hyperparameters.json").read_bytes())
    lock = json.loads(Path("reports/vn-012.json").read_bytes())
    assert cfg["hashes"] == lock["hashes"]
    assert cfg["revision"] == lock["revision"]
    assert set(cfg["counts"]) == {"train", "calibration", "operating"}
    assert len(cfg["svm_iterations"]) == cfg["folds"] == 5
    assert max(cfg["svm_iterations"] + [cfg["refit_iterations"]]) < cfg["svm"]["max_iter"]
    assert (ROOT / "learning_curve.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n")


def test_trial_evidence():
    cfg = json.loads((ROOT / "hyperparameters.json").read_bytes())
    trials = rows("trials.csv")
    history = rows("training_history.csv")
    final = rows("metrics.csv")
    assert len(trials) == cfg["trials"] == 20
    assert len(history) == 20 * 5 * 3 * 2
    assert len(final) == 20 * 5 * 2 + 3
    assert cfg["best"] == int(max(trials, key=lambda t: float(t["value"]))["number"])
    for t in trials:
        assert t["state"] == "COMPLETE"
        runs = [r for r in final if r["trial"] == t["number"] and r["split"] == "validation"]
        assert {int(r["fold"]) for r in runs} == set(range(5))
        assert sum(int(r["n"]) for r in runs) == 7269
        assert sum(float(r["recall"]) for r in runs)/5 == pytest.approx(float(t["value"]))
        for r in runs:
            steps = [h for h in history if h["trial"] == r["trial"] and h["fold"] == r["fold"]]
            for part in ("train", "validation"):
                assert [int(h["trees"]) for h in steps if h["split"] == part] == [24, 64, int(t["params_trees"])]
            assert steps[-1] == r
    for row in history + final:
        assert row["split"] in {"train", "validation", "refit", "calibration", "operating"}
        assert row["split_hash"] == cfg["hashes"]["vn012-keys.npz"]
        tp, fp, tn, fn = (int(row[k]) for k in ("tp", "fp", "tn", "fn"))
        assert tp + fp + tn + fn == int(row["n"])
        assert tp / (tp + fn) == pytest.approx(float(row["recall"]))
        assert fp / (fp + tn) == pytest.approx(float(row["fpr"]))
        if row["split"] in {"validation", "operating"}:
            assert 200 * fp < 3 * (fp + tn)
    assert {r["split"] for r in final[-3:]} == {"refit", "calibration", "operating"}
    assert len({r["threshold"] for r in final[-3:]}) == 1
