import csv
import json
from pathlib import Path

import pytest
from phisingml.training.stage_010 import build


def test_confirmation_is_read_only_and_private(tmp_path):
    out = tmp_path/"job"
    build(out)
    meta = json.loads((out/"kernel-metadata.json").read_text())
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    assert meta["kernel_sources"] == ["thomastedison/phisinglenai-b1-008"]
    code = (out/"score.py").read_text()
    assert ".fit(" not in code and "LOCK = {}" not in code
    assert "from eval.ml" not in code
    with Path("reports/kaggle-008.csv").open() as f:
        source = next(csv.DictReader(f))
    assert f'THRESHOLD = {source["threshold"]}' in code


def test_confirmation_accounting():
    info = json.loads(Path("reports/freeze010.json").read_text())
    assert set(info["shards"]) == {f"train-{i:03}.parquet" for i in (10, 30, 50)}
    assert not set(info["shards"]).intersection(info["excluded"])
    assert len(info["excluded"]) == 30
    counts = info["counts"]
    assert counts["source_rows"] == (info["n"] + counts["group_overlap"] +
                                     counts["invalid"] + counts["duplicates_or_conflicts"])
    with Path("reports/kaggle-010.csv").open() as f:
        row, = csv.DictReader(f)
    assert row["split_hash"] == info["split_hash"] and row["revision"] == info["revision"]
    assert row["split"] == "confirmation" and int(row["groups"]) == info["groups"]
    assert float(row["threshold"]) == 0.6648725144289723
    tp, fp, tn, fn = (int(row[k]) for k in ("tp", "fp", "tn", "fn"))
    assert tp+fn == info["positive"] and tp+fp+tn+fn == info["n"]
    assert float(row["recall"]) == pytest.approx(tp/(tp+fn))
    assert float(row["fpr"]) == pytest.approx(fp/(fp+tn))
