import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.training.median_049 import guard, thresholds
from phisingml.training.report_049 import summarize
from phisingml.training.stage_049 import build

ROOT = Path("reports/kaggle-049")
OLD = ROOT.parent/"kaggle-048"


def test_guard_ties_and_no_lowering():
    v = np.array([.5,.5,.7,.9])
    assert guard(.5,v,3)==np.nextafter(.5,np.inf)
    assert guard(.85,v,2)==.85
    assert guard(.1,v,0)>.9
    assert guard(.1,np.array([]),0)==.1


def test_bootstrap_and_fallback():
    rng = np.random.default_rng(1)
    g = np.arange(800)//2
    y = np.tile([0,1],400)
    full = np.arange(len(g))%7!=0
    z = rng.random((800,2))
    z[~full,1] = np.nan
    med,u = thresholds(y,g,full,z,47,1,50)
    assert (med,u)==thresholds(y,g,full,z,47,1,50)
    for name,w in (("W25",.25),("W50",.5)):
        assert u[name]>=med[name]
        p = np.where(full,w*z[:,0]+(1-w)*z[:,1]>=u[name],z[:,0]>=u["B1"])
        assert p[y==0].sum()<6


def test_private_and_hash(tmp_path):
    out = tmp_path/"job"
    build(out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["kernel_sources"]
    code = (out/"median.py").read_text()
    assert "hold011" not in code and "pilot_validation(" not in code
    sha = json.loads((ROOT/"sha256.json").read_bytes())
    assert hashlib.sha256(code.replace("\n","\r\n").encode()).hexdigest()==sha["script"]
    for name,value in sha["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value
    assert any("DONE" in r["data"] for r in json.loads((ROOT/"kaggle-log.json").read_bytes()))
    hist = pd.read_csv(ROOT/"history.csv")
    assert len(hist)==25 and (hist.cb_iter==180).all() and (hist.trees==400).all()


def test_048_replay_and_raw_medians():
    pd.testing.assert_frame_equal(pd.read_csv(ROOT/"splits.csv"),pd.read_csv(OLD/"splits.csv"))
    rows = pd.read_csv(ROOT/"folds.csv")
    old = pd.read_csv(OLD/"folds.csv")
    orig = rows.query("method=='original'").reset_index(drop=True)
    pd.testing.assert_frame_equal(orig[old.columns],old,rtol=0,atol=1e-10)
    tune = rows.query("part=='tune'")
    assert len(tune)==150 and (1000*tune.fp<15*(tune.fp+tune.tn)).all()
    assert (rows.threshold>=rows.raw).all()
    key = ["seed","fold","route"]
    med = tune.query("method=='median'").set_index(key)
    ref = pd.read_csv(OLD/"sensitivity.csv").query("mode=='threshold'").set_index(key)
    np.testing.assert_allclose(med.loc[ref.index,"raw"],ref.threshold_median,atol=1e-10,rtol=0)
    b1 = ref.xs("W25",level="route").b1_threshold_median
    np.testing.assert_allclose(med.xs("B1",level="route").raw,b1,atol=1e-10,rtol=0)


def test_counts_and_stability():
    f = pd.read_csv(ROOT/"folds.csv").query("part=='held'")
    key = ["seed","route","method"]
    cols = ["tp","fp","tn","fn"]
    m = pd.read_csv(ROOT/"metrics.csv")
    total = m.query("part=='all'").set_index(key).sort_index()
    pd.testing.assert_frame_equal(total[cols],f.groupby(key)[cols].sum())
    missing = m.query("part=='missing'")
    assert (missing.groupby(["seed","method"])[cols].nunique()==1).all().all()
    for r in pd.read_csv(ROOT/"changes.csv").itertuples():
        old,new = (total.loc[(r.seed,r.route,v)] for v in ("original","median"))
        assert new.tp-old.tp==r.rescued-r.lost and new.fp-old.fp==r.added-r.fixed
    summary = summarize(ROOT)
    pd.testing.assert_frame_equal(summary,pd.read_csv(ROOT/"summary.csv"))
    assert summary.query("method=='original'").set_index("route").violations[["W25","W50"]].tolist()==[6,5]
