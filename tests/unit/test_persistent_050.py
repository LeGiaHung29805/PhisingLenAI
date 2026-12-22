import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.training.persistent_050 import match, profile, repeat_groups
from phisingml.training.stage_050 import build

ROOT = Path("reports/kaggle-050")
OLD = ROOT.parent/"kaggle-048"


def test_repetition_is_grouped():
    hits = np.array([[1,0,1,0],[0,1,0,0],[1,0,0,0]],bool)
    cases,ever = repeat_groups(hits,np.array([0,0,1,2]))
    assert list(cases)==[0] and list(ever)==[True,True,False]
    assert not hits.all(axis=0).any()


def test_matched_control_mass_and_coverage():
    idx = np.array([0,0,1,1,2,2,3,4,4,5,5])
    y = np.zeros(len(idx),int)
    y[5] = 1
    full = np.ones(len(idx),bool)
    full[8:] = False
    counts = np.array([5,1,0,0,0,0,0,0,0,0,0])
    pairs = match(idx,y,full,counts,[0],np.array([0,1,1,1,0,1],bool))
    ix,refs = pairs[0]
    assert list(ix)==[0] and list(refs[0][0])==[2,3,4]
    np.testing.assert_allclose(refs[0][1],[.25,.25,.5])
    rows = []
    profile("case",pairs,np.arange(len(y))[:,None],["test"],"feature",rows)
    assert rows[0]["case"]==0 and rows[0]["control"]==3.25


def test_source_and_evidence(tmp_path):
    out = tmp_path/"job"
    build(out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["kernel_sources"]
    code = (out/"persistent.py").read_text()
    assert "hold011" not in code and "pilot_validation(" not in code
    sha = json.loads((ROOT/"sha256.json").read_bytes())
    assert hashlib.sha256(code.replace("\n","\r\n").encode()).hexdigest()==sha["script"]
    for name,value in sha["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value
    assert any("DONE" in r["data"] for r in json.loads((ROOT/"kaggle-log.json").read_bytes()))
    hist = pd.read_csv(ROOT/"history.csv")
    assert len(hist)==25 and (hist.cb_iter==180).all() and (hist.trees==400).all()
    assert (hist.shap_error<1e-6).all() and (hist.platt_slope>0).all()


def test_replay_and_error_counts():
    for file in ("splits.csv","folds.csv"):
        pd.testing.assert_frame_equal(pd.read_csv(ROOT/file),pd.read_csv(OLD/file),rtol=0,atol=1e-10)
    cohorts = pd.read_csv(ROOT/"cohorts.csv").set_index("cohort")
    comp = pd.read_csv(ROOT/"components.csv").set_index("cohort")
    rec = pd.read_csv(OLD/"recurrence.csv").query("appearances==5").set_index("route")
    for name in ("W25","W50"):
        allrows = cohorts.loc[name+"_all"]
        assert allrows.groups==rec.loc[name,"groups"] and allrows.events==rec.loc[name,"fp"]
        assert allrows.groups==cohorts.loc[name+"_shared","groups"]+cohorts.loc[name+"_only","groups"]
    assert cohorts.loc["W25_shared","groups"]==cohorts.loc["W50_shared","groups"]
    assert (comp.n==comp.both+comp.b1_only+comp.b3_only).all()
    assert (cohorts.events==comp.n+cohorts.missing).all()
    assert (cohorts.matched<=cohorts.groups).all()


def test_shap_blocks():
    df = pd.read_csv(ROOT/"profiles.csv")
    for _,part in df.groupby("cohort"):
        cols = ["case","control","delta"]
        features = part[part.kind=="shap"]
        blocks = part[part.kind=="shap_block"]
        assert len(features)==62 and len(blocks)==3
        np.testing.assert_allclose(features[cols].sum(),blocks[cols].sum(),atol=1e-9)
        # Raw case means use float32, but paired differences use float64.
        # Compare on the mean scale to avoid cancellation near zero delta.
        raw = part.kind.isin(["canonical_url","raw_b3"])
        np.testing.assert_allclose(part["case"][raw],(part.control+part.delta)[raw],
                                   rtol=2*np.finfo(np.float32).eps,atol=1e-12)
        np.testing.assert_allclose((part["case"]-part.control)[~raw],part.delta[~raw],rtol=0,atol=1e-9)
