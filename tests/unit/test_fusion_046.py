import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from phisingml.training.fusion_046 import cut, decide, folds, partition
from phisingml.training.stage_046 import build

ROOT = Path("reports/kaggle-046")


def test_nested_groups():
    g = np.repeat(np.arange(120),np.arange(120)%3+1)
    held = [h for _,_,_,h,_ in folds(g)]
    partition(g,np.arange(len(g)),*held)
    with pytest.raises(AssertionError):
        partition(np.array([1,1]),np.arange(2),np.array([0]),np.array([1]))


def test_strict_budget_and_fallback():
    assert cut(np.array([0,0,1,1]),np.array([.8,.8,.8,.9]),1)==.9
    y = np.r_[np.zeros(51),1,1]
    full = np.ones(55,bool)
    full[[0,-1]] = False
    p = np.r_[.95,np.zeros(50),.8,.9,.2,.85]
    q = np.r_[.95,.85,np.zeros(49),.8,.9,.95,.1]
    cuts,preds = decide(y,full,dict(B1=p,B3_first=q))
    assert cuts=={"B1":.8,"B3_first":.9}
    assert all(v[0] and v[-1] for v in preds.values())
    assert preds["B3_first"][-2] and not preds["B1"][-2]


def test_kaggle_source_and_evidence(tmp_path):
    out = tmp_path/"job"
    build(out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["kernel_sources"]
    code = (out/"fusion.py").read_text()
    assert "hold011" not in code and "pilot_validation(" not in code
    sha = json.loads((ROOT/"sha256.json").read_bytes())
    assert hashlib.sha256(code.replace("\n","\r\n").encode()).hexdigest()==sha["script"]
    for name,value in sha["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value
    log = json.loads((ROOT/"kaggle-log.json").read_bytes())
    assert any("DONE" in r["data"] for r in log)
    hist = pd.read_csv(ROOT/"history.csv")
    assert len(hist)==20 and (hist.cb_iter==180).all() and (hist.trees==400).all()


def test_fold_counts_and_paired_changes():
    rows = pd.read_csv(ROOT/"folds.csv")
    cols = ["tp","fp","tn","fn"]
    tune = rows.query("part=='tune' and route not in ['OR','AND']")
    assert (50*tune.fp < tune.fp+tune.tn).all()
    sums = rows.query("part=='held'").groupby("route")[cols].sum()
    metrics = pd.read_csv(ROOT/"metrics.csv")
    total = metrics.query("part=='all'").set_index("route")
    assert len(total)==8 and (total.n==10889).all()
    np.testing.assert_array_equal(total.loc[sums.index,cols],sums)
    html = metrics.query("part=='html'").set_index("route")
    missing = metrics.query("part=='missing'").iloc[0]
    for col in cols:
        assert (total[col]-html[col]==missing[col]).all()
    for row in pd.read_csv(ROOT/"changes.csv").query("part=='all'").itertuples():
        assert total.tp[row.route]-total.tp[row.reference]==row.rescued-row.lost
        assert total.fp[row.route]-total.fp[row.reference]==row.added_fp-row.fixed_fp
