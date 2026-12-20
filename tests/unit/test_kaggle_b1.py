import csv
import json
from pathlib import Path

import pytest
from phisingml.training.stage_006 import build


@pytest.mark.parametrize("run", ["006", "007", "008", "009"])
def test_b1_kaggle_exports(tmp_path, run):
    folder = tmp_path / run
    build(folder, "owner", run)
    meta = json.loads((folder/"kernel-metadata.json").read_text())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    assert len(meta["dataset_sources"]) == 3
    src = (folder/"train.py").read_text()
    assert f'iteration = "{run}"' in src and "from phisingml" not in src
    with Path(f"reports/kaggle-{run}.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == {"006": 6, "007": 9, "008": 3, "009": 3}[run]
    for row in rows:
        assert row["run"] == run and row["device"] == "CPU"
        tp, fp, tn, fn = [int(row[k]) for k in ("tp", "fp", "tn", "fn")]
        assert tp+fp+tn+fn == int(row["n"])
        assert tp/(tp+fn) == pytest.approx(float(row["recall"]))
        assert fp/(tn+fp) == pytest.approx(float(row["fpr"]))
        assert row["split"] in {"validation", "operating", "challenge"}
        if row["split"] == "challenge":
            op, = [r for r in rows if r["split"] == "operating" and r["model"] == row["model"]]
            assert op["threshold"] == row["threshold"]

        if run == "009":
            assert row["model"] == "svm-extra-cat"
            if row["split"] == "operating":
                assert 200 * fp < 3 * (fp + tn)
            if row["split"] == "validation":
                assert 50 * fp < fp + tn
            with Path("reports/kaggle-008.csv").open() as prior:
                old, = [r for r in csv.DictReader(prior) if r["split"] == row["split"]]
            for field in ("split_hash", "revision", "n", "cohort"):
                assert row[field] == old[field]
            assert tp + fn == int(old["tp"]) + int(old["fn"])
