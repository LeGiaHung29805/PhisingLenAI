import json

import pytest

np = pytest.importorskip("numpy")
pd = pytest.importorskip("pandas")
pytest.importorskip("xgboost")

from phisingml.datasets.scale_freeze import isolate, partition
from phisingml.training.scale_011 import milestones, rank
from phisingml.training.stage_scale import build


def test_bridges_conflicts_and_pilot_exclusion():
    df = pd.DataFrame([dict(domain=str(i), content_hash=str(i), url_hash=str(i), cluster=str(i),
                             snapshot_id=str(i), pilot=-1, origin="fresh", label=i%2, url="fixture",
                             shard="train-002.parquet") for i in range(100)])
    df.loc[0, "origin"] = "protected"
    df.loc[1, "cluster"] = "0"
    df.loc[2, "domain"] = "1"
    df.loc[4, "url_hash"] = "3"
    df.loc[6, "content_hash"] = "8"
    df.loc[9, ["pilot", "origin"]] = [3, "pilot"]
    df.loc[10, "domain"] = "9"
    clean, counts = isolate(df)
    assert counts["overlap"] == 2 and counts["duplicates_or_conflicts"] == 3
    assert not set(clean.index).intersection({0, 1, 2, 3, 4})
    assert clean.loc[[9, 10], "fit_only"].all()
    result = partition(clean, (15, 15, 15))
    assert result[result.domain == "9"].split.eq("train").all()
    assert result.groupby("group_id").split.nunique().max() == 1
    assert result.split.nunique() == 4


def test_nested_whole_groups_without_padding():
    groups = np.repeat(np.arange(19000), 3)
    assert milestones(groups) == {10890: "10889", 50001: "50000", 57000: "full"}
    assert milestones(np.arange(100001))[100000] == "100000"
    assert milestones(np.arange(50000))[50000] == "full"
    with pytest.raises(ValueError):
        milestones(np.array([1, 2, 1]))
    assert rank(dict(recall=.81, fpr=.014, pr_auc=.91)) > rank(dict(recall=.8, fpr=.01, pr_auc=.95))


def test_cpu_only_staging(tmp_path):
    manifest = tmp_path/"demo.json"
    manifest.write_text('{"revision":"sample"}')
    out = tmp_path/"job"
    build(out, manifest)
    meta = json.loads((out/"kernel-metadata.json").read_text())
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    script = (out/"train.py").read_text()
    assert "from phisingml" not in script and "from eval.ml" not in script
    assert script.index('print("Locked"') < script.index('checked("hold011.npy")')


def test_scoring_survives_bundle_roundtrip(tmp_path):
    import joblib
    from scipy.sparse import csr_matrix
    from phisingml.training.scale_011 import fit, margins
    rng = np.random.default_rng(42)
    x = csr_matrix(rng.integers(0, 3, size=(64, 12)).astype("float32"))
    numeric = rng.normal(size=(64, 28)).astype("float32")
    y = np.arange(64) % 2
    bundle = fit(x, numeric, y)
    scores = margins(bundle, x, numeric)
    assert scores.shape == (64, 2) and np.isfinite(scores).all()
    path = tmp_path/"fixture.joblib"
    joblib.dump(bundle, path)
    np.testing.assert_allclose(margins(joblib.load(path), x, numeric), scores)


def test_scale_accounting_and_selection():
    import csv
    from pathlib import Path

    report = json.loads(Path("reports/scale-011.json").read_bytes())
    counts = report["counts"]
    splits = report["summary"]
    removed = sum(counts[k] for k in ("reserved", "overlap", "invalid", "duplicates_or_conflicts"))
    assert removed + sum(s["n"] for s in splits.values()) == counts["source_train"] == 498255
    assert counts["author_keys"] == 168060
    with Path("reports/kaggle-011.csv").open() as stream:
        *curve, final = csv.DictReader(stream)
    assert [int(row["fit_n"]) for row in curve] == [10889, 50000, splits["train"]["n"]]
    assert final["split"] == "confirmation"
    for row in curve + [final]:
        assert row["revision"] == report["revision"]
        assert row["split_hash"] == report["hashes"]["split011.npz"]
        tp, fp, tn, fn = (int(row[k]) for k in ("tp", "fp", "tn", "fn"))
        assert tp + fn == splits[row["split"]]["positive"]
        assert tp + fp + tn + fn == splits[row["split"]]["n"]
        assert float(row["recall"]) == pytest.approx(tp/(tp+fn))
        assert float(row["fpr"]) == pytest.approx(fp/(fp+tn))
        if row["split"] == "validation":
            assert 200*fp < 3*(tn+fp)
    winner = max(curve, key=lambda r: rank({k:float(r[k]) for k in ("recall","fpr","pr_auc")}))
    assert (final["fit_n"], final["threshold"]) == (winner["fit_n"], winner["threshold"])
