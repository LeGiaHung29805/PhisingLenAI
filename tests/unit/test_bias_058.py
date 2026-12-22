import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.training.bias_058 import fixed, matched, reweight
from phisingml.training.stage_058 import build, cutoffs

ROOT = Path("reports/kaggle-058")


def test_partial_balance():
    y = np.repeat([0,1],10)
    cells = np.r_[np.zeros(9),1,0,np.ones(9)].astype(int)
    old = np.where(y,3.,1.)
    w = reweight(y,cells,old)
    assert w[9]>w[0] and w[10]>w[11]
    for label in (0,1):
        assert np.isclose(w[y==label].sum(),old[y==label].sum())


def test_matched_overlap():
    # Third stratum has no counterpart. First two carry mass 1 and 2.
    side = np.array([0,0,1,0,0,1,1,0],bool)
    strata = np.array([0,0,0,1,1,1,1,2])[:,None]
    err = np.array([0,0,1,0,1,0,1,1],bool)
    result = matched(side,strata,err)
    assert result["covered0"]==4 and result["covered1"]==3 and result["mass"]==3
    np.testing.assert_allclose([result["rate0"],result["rate1"]],[1/3,2/3])
    assert matched(side[:2],strata[:2],err[:2])["mass"]==0


def test_locked_fallback():
    p = np.array([.6,.7,.2])
    q = np.array([np.nan,.8,.8])
    cuts = {"B1":.6,"W25":.65,"W50":.75}
    results = list(fixed(p,q,np.isfinite(q),cuts))
    assert all(pred[0] and pred[1] for _,_,pred in results)
    assert results[1][2][2] and not results[2][2][2]


def test_private_source_and_hashes(tmp_path):
    out = tmp_path/"job"
    build(out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["kernel_sources"]
    code = (out/"bias.py").read_text()
    assert "hold011" not in code and "pilot_validation(" not in code
    sha = json.loads((ROOT/"sha256.json").read_bytes())
    assert hashlib.sha256(code.replace("\n","\r\n").encode()).hexdigest()==sha["script"]
    for name,value in sha["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value
    assert any("DONE" in r["data"] for r in json.loads((ROOT/"kaggle-log.json").read_bytes()))
    hist = pd.read_csv(ROOT/"history.csv")
    assert len(hist)==50 and (hist.trees==400).all()
    assert (hist.query("trial=='base'").cb_iter==180).all()


def test_047_replay_and_fixed_cutoffs():
    old = ROOT.parent/"kaggle-047"
    splits = pd.read_csv(ROOT/"splits.csv")
    ref = pd.read_csv(old/"splits.csv").query("seed!=0")
    pd.testing.assert_frame_equal(splits,ref[splits.columns].reset_index(drop=True))
    rows = pd.read_csv(ROOT/"folds.csv",converters={"threshold":float})
    sha,cuts = cutoffs()
    assert json.loads((ROOT/"hyperparameters.json").read_bytes())["fixed_cut_sha"]==sha
    assert len(rows)==300
    assert all(row.threshold==cuts[row.seed,row.fold,row.route] for row in rows.itertuples())
    base = rows.query("trial=='base'").reset_index(drop=True)
    ref = pd.read_csv(old/"folds.csv").query("seed!=0 and budget==15").drop(columns="budget")
    # Test the held predictions and the floating-point boundary separately.
    new = base.query("part=='held'")[ref.columns].reset_index(drop=True)
    old = ref.query("part=='held'").reset_index(drop=True)
    pd.testing.assert_frame_equal(new,old,atol=1e-10,rtol=0)
    idx = ["seed","fold","route"]
    audit = pd.read_csv(ROOT/"boundary.csv").set_index(idx).sort_index()
    tune = ref.query("part=='tune'").set_index(idx).sort_index()
    fixed_tune = base.query("part=='tune'").set_index(idx).sort_index()
    assert len(audit)==75 and audit.delta.abs().max()<1e-10
    assert (audit.held_changes==0).all() and (audit.fp_changes==0).all()
    assert (audit.replay_tp==tune.tp).all() and (audit.replay_fp==tune.fp).all()
    assert (audit.tune_changes==(fixed_tune.tp-tune.tp).abs()).all()
    assert (fixed_tune.fp==tune.fp).all()
    assert (audit.tune_changes<=1).all()
    w = pd.read_csv(ROOT/"weights.csv").groupby(["seed","fold","label"])[["before","after"]].sum()
    np.testing.assert_allclose(w.before,w.after)


def test_paired_counts():
    keys = ["seed","route","trial"]
    cols = ["tp","fp","tn","fn"]
    m = pd.read_csv(ROOT/"metrics.csv").set_index(keys).sort_index()
    slices = pd.read_csv(ROOT/"slices.csv")
    for f in (pd.read_csv(ROOT/"folds.csv").query("part=='held'"),slices):
        pd.testing.assert_frame_equal(m[cols],f.groupby(keys)[cols].sum())
    idx = ["seed","route","https","root"]
    a = slices.query("trial=='weighted'").set_index(idx).sort_index()
    b = slices.query("trial=='base'").set_index(idx).sort_index()
    c = pd.read_csv(ROOT/"changes.csv").set_index(idx).sort_index()
    assert (a.tp-b.tp==c.rescued-c.lost).all()
    assert (a.fp-b.fp==c.added-c.fixed).all()
    matched_rows = pd.read_csv(ROOT/"matched.csv")
    assert len(matched_rows)==120
    assert (matched_rows.mass>0).all()
    np.testing.assert_allclose(matched_rows.rate1-matched_rows.rate0,matched_rows.gap,atol=1e-10)


def test_repeatability_and_summary():
    from phisingml.training.report_058 import summarize

    for name in ("metrics.csv","slices.csv","changes.csv"):
        pd.testing.assert_frame_equal(pd.read_csv(ROOT/"v1"/name),pd.read_csv(ROOT/name),rtol=0,atol=1e-10)
    summary,groups = summarize(ROOT)
    for name,table in (("summary",summary),("by_structure",groups)):
        pd.testing.assert_frame_equal(table.reset_index(),pd.read_csv(ROOT/(name+".csv")))
