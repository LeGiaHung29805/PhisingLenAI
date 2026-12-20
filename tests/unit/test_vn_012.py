import csv
import json
from pathlib import Path

import pytest

from phisingml.training.stage_vn_012 import build


def test_private_transfer_job(tmp_path):
    out = tmp_path / "stage"
    build(out)
    meta = json.loads((out / "kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    assert meta["kernel_sources"] == ["thomastedison/phisinglenai-scale-b1-011"]
    assert meta["dataset_sources"] == ["thomastedison/phisinglenai-vn-012"]
    code = (out / "train.py").read_text()
    assert "from phisingml" not in code and "from eval." not in code
    assert "LOCK = {}" not in code


def test_frozen_transfer_metrics():
    lock = json.loads(Path("reports/vn-012.json").read_bytes())
    counts = lock["counts"]
    assert sum(c["n"] for c in counts) + lock["extra_excluded"] == 13876
    assert {c["split"] for c in counts} == {"train", "calibration", "operating", "challenge"}
    with Path("reports/kaggle-011.csv").open() as f:
        base, = [r for r in csv.DictReader(f) if r["split"] == "confirmation"]
    with Path("reports/kaggle-012.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 7
    for row in rows:
        assert row["revision"] == lock["revision"]
        assert row["split_hash"] == lock["hashes"]["vn012-keys.npz"]
        assert row["base_sha256"] == base["sha256"]
        tp, fp, tn, fn = (int(row[k]) for k in ("tp", "fp", "tn", "fn"))
        split = row["split"]
        assert split in {"operating", "challenge", "known-only"}
        cohort = [c for c in counts if (c["split"] == split or
                  (split == "known-only" and c["split"] == "challenge" and c["scheme"] in {"http", "https"}))]
        assert tp + fn == sum(c["n"] for c in cohort if c["label"])
        assert tp + fn + tn + fp == int(row["n"]) == sum(c["n"] for c in cohort)
        assert float(row["fpr"]) == pytest.approx(fp / (tn + fp))
        if tp + fn:
            assert float(row["recall"]) == pytest.approx(tp / (tp + fn))
        else:
            assert not row["recall"]
        if row["model"].startswith("011-"):
            assert row["threshold"] == base["threshold"]
        elif split == "operating":
            assert 200 * fp < 3 * (fp + tn)
        else:
            op, = [r for r in rows if r["model"] == row["model"] and r["split"] == "operating"]
            assert op["threshold"] == row["threshold"]
