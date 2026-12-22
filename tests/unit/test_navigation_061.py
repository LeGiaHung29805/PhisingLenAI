import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.training.navigation_061 import boundary, changes, design, NAV
from phisingml.training.stage_061 import build
from phisingml.training.summary_061 import summarize, contrast

ROOT = Path("reports/kaggle-061")
OLD = ROOT.parent/"kaggle-060"


def test_navigation_design():
    names = json.loads((ROOT.parent/"kaggle-059/dom059.json").read_bytes())["names"]
    trials = design(names)
    assert len(trials)==11 and trials["Navigation"]==NAV
    for i in NAV:
        assert trials["add_"+names[i]]==(i,)
        assert trials["drop_"+names[i]]==tuple(j for j in NAV if j!=i)


def test_navigation_boundaries():
    y = np.array([0,0,0,1,1,1])
    old = np.array([.49,.5,.1,.2,.8,.3])
    now = np.array([.5,.49,.6,.7,.1,.6])
    assert boundary(y,old,now,.5)==dict(near=2,added=2,fixed=1,near_added=1,near_fixed=1)
    x = changes(y,np.array([0,0,1,2,2,3]),y>=0,old>=.5,now>=.5)
    assert x["tp_up"]==x["fp_up"]==1 and x["tp_down"]==x["fp_down"]==0
    assert x["rescued"]==x["added"]==2 and x["lost"]==x["fixed"]==1


def test_job(tmp_path):
    out = tmp_path/"job"
    build(out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    code = (out/"navigation.py").read_text()
    assert 'filters=[("split","=","train")]' in code and "def decisions(" not in code
    assert "hold011" not in code and "pilot_validation(" not in code
    sha = json.loads((ROOT/"sha256.json").read_bytes())
    assert hashlib.sha256(code.replace("\n","\r\n").encode()).hexdigest()==sha["script"]
    for name,expected in sha["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected
    hist = pd.read_csv(ROOT/"history.csv")
    assert len(hist)==300 and (hist.cb_iter==180).all()
    assert hist.groupby(["seed","fold"]).trial.nunique().eq(12).all()
    names = json.loads((ROOT/"hyperparameters.json").read_bytes())["dom"]["names"]
    for trial,cols in design(names).items():
        assert hist[hist.trial==trial].extras.eq("|".join(names[i] for i in cols)).all()


def test_replay():
    pd.testing.assert_frame_equal(pd.read_csv(ROOT/"splits.csv"),pd.read_csv(OLD/"splits.csv"))
    for name in ("metrics","slices","misses","repeated"):
        def load(folder):
            frame = pd.read_csv(folder/(name+".csv"))
            return frame[frame.trial.isin(["base","Navigation"])].reset_index(drop=True)
        pd.testing.assert_frame_equal(load(ROOT),load(OLD),atol=1e-10,rtol=0)
    def folds(folder):
        return pd.read_csv(folder/"folds.csv",converters={"threshold":float})
    f = folds(ROOT)
    assert len(f)==1850
    keys = ["seed","fold","part","route"]
    ref = folds(OLD).query("trial=='base'").set_index(keys)
    assert (f.threshold.to_numpy()==ref.loc[f.set_index(keys).index,"threshold"].to_numpy()).all()
    keys = ["seed","trial","route"]
    cols = ["tp","fp","tn","fn"]
    m = pd.read_csv(ROOT/"metrics.csv").set_index(keys).sort_index()
    for t in (f.query("part=='held'"),pd.read_csv(ROOT/"slices.csv")):
        pd.testing.assert_frame_equal(t.groupby(keys)[cols].sum(),m[cols])


def test_direction_and_counts():
    x = pd.read_csv(ROOT/"states.csv")
    assert len(x)==420
    cols = ["rescued","lost","fixed","added","n","positives"]
    assert not x.query("state=='missing'")[cols[:4]].to_numpy().any()
    keys = ["seed","trial"]
    all_rows = x.query("state=='all'").set_index(keys).sort_index()
    pieces = x.query("state!='all' and state!='usable'").groupby(keys)[cols].sum()
    pd.testing.assert_frame_equal(pieces,all_rows[cols])
    m = pd.read_csv(ROOT/"metrics.csv").query("route=='W25'").set_index(keys)
    for (seed,trial),row in all_rows.iterrows():
        a,b = (trial,"Navigation") if trial.startswith("drop_") else ("base",trial)
        assert m.loc[(seed,b),"tp"]-m.loc[(seed,a),"tp"]==row.rescued-row.lost
        assert m.loc[(seed,b),"fp"]-m.loc[(seed,a),"fp"]==row.added-row.fixed
    e = pd.read_csv(ROOT/"edges.csv")
    tune = pd.read_csv(ROOT/"folds.csv").query("route=='W25' and part=='tune'")
    ref = tune.query("trial=='base'").set_index(["seed","fold"]).fp
    assert (e.near_added<=e.added).all() and (e.near_fixed<=e.fixed).all()
    assert len(e)==len(tune)==300
    for row in e.itertuples():
        key = row.seed,row.fold,row.trial
        assert tune.set_index(["seed","fold","trial"]).loc[key,"fp"]==ref[row.seed,row.fold]+row.added-row.fixed
    pd.testing.assert_frame_equal(contrast(ROOT),pd.read_csv(ROOT/"contrasts.csv"))
    pd.testing.assert_frame_equal(summarize(ROOT),pd.read_csv(ROOT/"summary.csv",index_col=[0,1]),atol=1e-9)
