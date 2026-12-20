"""Check aggregate-only exports against the registered 015 decision rule."""
import csv
import json
from pathlib import Path
from statistics import mean

import pytest

from phisingml.training.stage_015 import build


ROOT = Path("reports/kaggle-015")


def rows(name):
    with (ROOT / name).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def test_015_sources(tmp_path):
    out = tmp_path / "job"
    build(out)
    meta = json.loads((out / "kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    assert set(meta["dataset_sources"]) == {"thomastedison/phisinglenai-scale-011",
                                          "thomastedison/phisinglenai-lexical-006"}
    code = (out / "train.py").read_text()
    assert "hold011.npy" not in code and "from phisingml" not in code and "from eval." not in code
    cfg = json.loads((ROOT / "hyperparameters.json").read_bytes())
    prior = json.loads(Path("reports/scale-011.json").read_bytes())
    assert cfg["counts"] == [67120, 22707]
    assert cfg["lock"]["revision"] == prior["revision"]
    assert cfg["lock"]["extractor"] == prior["extractor"]
    assert cfg["lock"]["hashes"] == {k:v for k,v in prior["hashes"].items() if k != "hold011.npy"}
    assert cfg["steps"] == [64, 200, 400]
    assert (ROOT / "learning_curve.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n")


def test_015_folds_and_thresholds():
    cfg = json.loads((ROOT / "hyperparameters.json").read_bytes())
    history = rows("training_history.csv")
    final = rows("metrics.csv")
    assert [r for r in history if r["trees"] == "400"] == final
    blocks = {}
    for r in history:
        assert r["device"] == "CPU" and r["run"] == "015"
        assert r["split_hash"] == cfg["lock"]["hashes"]["split011.npz"]
        assert r["fold_hash"] == cfg["fold_hash"]
        assert 0 < int(r["svm_iter"]) < 5000
        assert 0 < int(r["logistic_iter"]) < cfg["calibration"]["max_iter"]
        tp, fp, tn, fn = (int(r[k]) for k in ("tp", "fp", "tn", "fn"))
        assert int(r["n"]) == tp + fp + tn + fn
        assert float(r["fpr"]) == pytest.approx(fp / (fp+tn))
        assert float(r["recall"]) == pytest.approx(tp / (tp+fn))
        if r["split"] == "validation":
            assert 200*fp < 3*(fp+tn)
        blocks.setdefault((r["seed"], r["trial"], r["fold"], r["trees"]), []).append(r)
    assert len(blocks) == len(rows("summary.csv"))*15
    for block in blocks.values():
        assert [r["split"] for r in block] == ["train", "calibration", "validation"]
        assert sum(int(r["n"]) for r in block) == 89827
        assert len({r["threshold"] for r in block}) == 1


def test_015_grid_and_seed_repeats():
    cfg = json.loads((ROOT / "hyperparameters.json").read_bytes())
    trials = rows("trials.csv")
    summary = rows("summary.csv")
    metrics = rows("metrics.csv")
    assert len(trials) == 6 and all(t["state"] == "COMPLETE" for t in trials)
    first = [s for s in summary if s["seed"] == "42"]
    assert len(first) == 6
    assert {(float(s["C"]), s["weight"]) for s in first} == {
        (c, w) for c in (.25, 1., 4.) for w in ("none", "balanced")}
    baseline, = [s for s in first if float(s["C"]) == 1 and s["weight"] == "none"]
    best = max(first, key=lambda s: (float(s["recall"]), -float(s["fpr"]), s == baseline))
    assert int(best["trial"]) == cfg["best"]
    assert {s["seed"] for s in summary} == {"42", "2026", "2027"}
    for seed in ("2026", "2027"):
        assert {s["trial"] for s in summary if s["seed"] == seed} == {baseline["trial"], best["trial"]}
    for s in summary:
        valid = [r for r in metrics if r["split"] == "validation" and
                 all(r[k] == s[k] for k in ("seed", "trial", "C", "weight"))]
        assert len(valid) == 5 and {int(r["fold"]) for r in valid} == set(range(5))
        assert sum(int(r["n"]) for r in valid) == 89827
        for key in ("tp", "fp", "tn", "fn"):
            assert int(s[key]) == sum(int(r[key]) for r in valid)
        for key in ("recall", "fpr"):
            assert float(s[key]) == pytest.approx(mean(float(r[key]) for r in valid))
        if s["seed"] == "42":
            trial, = [t for t in trials if t["number"] == s["trial"]]
            assert float(trial["value"]) == pytest.approx(float(s["recall"]))
