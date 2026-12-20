import csv
import json
from pathlib import Path
from statistics import mean, stdev

import pytest

from phisingml.training.stage_vn_014 import build

ROOT = Path("reports/kaggle-014")


def rows(name):
    with (ROOT / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_staged_job(tmp_path):
    folder = tmp_path / "job"
    build(folder)
    meta = json.loads((folder / "kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    assert meta["dataset_sources"] == ["thomastedison/phisinglenai-vn-012"]
    source = (folder / "train.py").read_text()
    assert 'use = split == "train"' in source
    assert "from phisingml" not in source and "from eval." not in source
    cfg = json.loads((ROOT / "hyperparameters.json").read_bytes())
    lock = json.loads(Path("reports/vn-012.json").read_bytes())
    assert cfg["hashes"] == lock["hashes"] and cfg["revision"] == lock["revision"]
    assert cfg["counts"] == [6043, 1226]
    assert (ROOT / "learning_curve.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n")


def test_paired_thresholds_and_sampling():
    history = rows("training_history.csv")
    assert len(history) == 360
    assert [r for r in history if r["trees"] in {"0", "400"}] == rows("metrics.csv")
    for seed in ("42", "2026", "2027"):
        part = [r for r in history if r["seed"] == seed]
        assert len({r["val_hash"] for r in part}) == 5
        for i in range(5):
            fold = [r for r in part if int(r["fold"]) == i]
            op, = {r["threshold_hash"] for r in fold}
            val, = {r["val_hash"] for r in fold}
            assert op != val
            assert {r["val_hash"] for r in part if int(r["fold"]) == (i+1)%5} == {op}
            for sampling in ("full", "1to1"):
                fit = [r for r in fold if r["sampling"] == sampling]
                train, = {r["train_hash"] for r in fit}
                assert train not in {op, val}
                for trees in ("0", "24", "64", "400"):
                    step = [r for r in fit if r["trees"] == trees]
                    assert len({r["threshold"] for r in step}) == 1
                    assert [r["split"] for r in step] == ["train", "threshold", "validation"]
                    for r in step:
                        tp, fp, tn, fn = (int(r[k]) for k in ("tp", "fp", "tn", "fn"))
                        assert 0 < int(r["iterations"]) < 5000
                        assert tp + fp + tn + fn == int(r["n"])
                        assert tp/(tp+fn) == pytest.approx(float(r["recall"]))
                        assert fp/(fp+tn) == pytest.approx(float(r["fpr"]))
                        if r["split"] == "threshold":
                            assert 200*fp < 3*(fp+tn)
                        if sampling == "1to1" and r["split"] == "train":
                            assert tp+fn == tn+fp


def test_stability_counts():
    metrics = rows("metrics.csv")
    seeds = rows("by_seed.csv")
    summary = rows("summary.csv")
    assert len(metrics) == 180 and len(seeds) == 12 and len(summary) == 4
    for s in seeds:
        valid = [r for r in metrics if r["split"] == "validation"
                 and all(r[k] == s[k] for k in ("seed", "model", "sampling"))]
        assert len(valid) == 5
        tp, fp, tn, fn = (sum(int(r[k]) for r in valid) for k in ("tp", "fp", "tn", "fn"))
        assert tp+fn == 1226 and tn+fp == 6043
        assert float(s["recall"]) == pytest.approx(tp/1226)
        assert float(s["fpr"]) == pytest.approx(fp/6043)
        assert s["passed"] == str(5*tp >= 4*1226 and 50*fp < 6043)
    for row in summary:
        cohort = [s for s in seeds if all(s[k] == row[k] for k in ("model", "sampling"))]
        assert len(cohort) == 3
        assert int(row["seeds_passed"]) == sum(s["passed"] == "True" for s in cohort)
        for k in ("recall", "fpr"):
            values = [float(s[k]) for s in cohort]
            assert float(row[k]) == pytest.approx(mean(values))
            assert float(row[k+"_sd"]) == pytest.approx(stdev(values))
