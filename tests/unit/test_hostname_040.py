import json
from pathlib import Path
import runpy

import numpy as np
import pandas as pd
import pytest

from phisingml.training.stage_040 import build


@pytest.fixture(scope="module")
def job(tmp_path_factory):
    out = tmp_path_factory.mktemp("040")/"job"
    build(out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    assert meta["kernel_sources"]==["thomastedison/phisinglenai-hostname-039"]
    assert not any("test" in s or "confirm" in s for s in meta["dataset_sources"])
    # Linux resource is only used for Kaggle peak RSS, absent on Windows.
    import sys
    with pytest.MonkeyPatch.context() as mp:
        mp.setitem(sys.modules,"resource",object())
        return runpy.run_path(str(out/"audit.py"))


def test_transitive_domain_and_signature_links(job):
    df = pd.DataFrame(dict(group=["ph_7","ph_8","vn_2","vn_3","vn_3","vn_4"],
                           source=["ph","ph","vn","vn","vn","vn"],key=list("abcbde")))
    folds,n = job["assign"](df,[7,7,7,-1])
    assert n==2 and len(set(folds[:5]))==1
    assert np.array_equal(folds,job["assign"](df,[7,7,7,-1])[0])


@pytest.mark.parametrize("n",[1,49,50,51,100,101])
def test_strict_budget(job,n):
    neg = np.linspace(.01,.99,n)
    cut = job["threshold"](neg)
    assert (neg>=cut).sum()==(n-1)//50
    assert job["threshold"](np.ones(n))>1


def test_host_balanced_metrics(job):
    result = job["metrics"](np.array([1,1,0,0]),np.array([1,1,0,1]),
                            np.array([.9,.9,.2,.7]),np.array([.5,.5,1.,1.]))
    assert result["tp"]==1 and result["fpr"]==.5 and result["recall"]==1


def test_kaggle_evidence(job):
    root = Path("reports/kaggle-040")
    import hashlib
    hashes = json.loads((root/"sha256.json").read_bytes())
    for file,sha in hashes["files"].items():
        assert hashlib.sha256((root/file).read_bytes()).hexdigest()==sha
    config = json.loads((root/"hyperparameters.json").read_bytes())
    assert config["inputs"]==job["OUTPUTS"] and config["spec"]=="8fa1008"
    log = json.loads((root/"kaggle-log.json").read_bytes())
    assert any(config["split_hash"] in item["data"] for item in log)
    assert any("COMPLETE" in item["data"] for item in log)
    splits = pd.read_csv(root/"splits.csv")
    history = pd.read_csv(root/"history.csv")
    stats = pd.read_csv(root/"metrics.csv")
    assert len(splits)==15 and len(history)==60 and len(stats)==54
    assert set(splits["mode"])=={"ph","vn","both"}
    assert (splits.cut==splits[["ph_limit","vn_limit"]].max(axis=1)).all()
    assert splits.groupby("fold").valid.nunique().max()==1
    assert (splits.ph_limit.isna()==splits["mode"].eq("vn")).all()
    assert (splits.vn_limit.isna()==splits["mode"].eq("ph")).all()
    assert (splits.trees==400).all() and (splits.svm_iter<5000).all()
    for (mode,fold),steps in history.groupby(["mode","fold"]):
        assert steps.trees.tolist()==[100,200,300,400]
    assert np.allclose(stats.recall,stats.tp/(stats.tp+stats.fn))
    assert np.allclose(stats.fpr,stats.fp/(stats.tn+stats.fp))
    cols = ["tp","fp","tn","fn"]
    for (mode,source),data in stats.groupby(["mode","source"]):
        folds = data[data.fold>=0]
        pooled = data[data.fold==-1].set_index("view")
        full = pooled.loc["all"]
        assert set(folds.fold)==set(range(5))
        assert (full.n,full.positive)=={"ph":(89827,22707),"vn":(7452,1228)}[source]
        assert (folds[cols].sum()==full[cols]).all()
        assert (pooled.loc[["candidate","blocked"],cols].sum()==full[cols]).all()
        assert np.isclose(pooled.loc["unique",cols].sum(),{"ph":78551,"vn":7449}[source])
