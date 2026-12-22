import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.training.diagnose_063 import matched, flags
from phisingml.training.stage_063 import build

ROOT = Path("reports/kaggle-063")
OLD = ROOT.parent/"kaggle-062"
ARMS = ["base","add_usable_links","bin_split"]


def test_overlap():
    s = np.array([0,0,0,0,1,2])
    g = np.array([1,1,2,3,4,5])
    left = np.array([1,1,1,0,1,0],bool)
    y = np.array([1,1,0,0,0,1])
    raw = matched(s,g,left,~left,y,False)
    assert raw["overlap"]==1 and raw["left_used"]==3 and raw["right_used"]==1
    assert raw["gap"]==2/3 and matched(s,g,left,~left,y,True)["gap"]==.5
    assert "gap" not in matched(s,g,s==1,s==2,y,False)


def test_proxy_flags():
    x = np.zeros((2,62))
    x[0,[28,29,49,51]] = [4096,20,.01,1]
    dom = np.zeros((2,21))
    dom[1,11] = 1
    f = flags(x,dom)
    for name in ("small","incomplete","sparse","sensitive"):
        assert f[name].tolist()==[False,True]


def test_job(tmp_path):
    out = tmp_path/"job"
    build(out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    code = (out/"diagnosis.py").read_text()
    assert 'filters=[("split","=","train")]' in code and "def decisions(" not in code
    assert "hold011" not in code and "pilot_validation(" not in code
    sha = json.loads((ROOT/"sha256.json").read_bytes())
    assert hashlib.sha256(code.replace("\n","\r\n").encode()).hexdigest()==sha["script"]
    for name,expected in sha["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected
    hist = pd.read_csv(ROOT/"history.csv")
    assert len(hist)==75 and (hist.cb_iter==180).all()
    assert hist.groupby(["seed","fold"]).trial.nunique().eq(3).all()


def test_replay():
    pd.testing.assert_frame_equal(pd.read_csv(ROOT/"splits.csv"),pd.read_csv(OLD/"splits.csv"))
    for name in ("metrics","slices","misses","repeated","states","folds"):
        def load(folder):
            frame = pd.read_csv(folder/(name+".csv"),converters={"threshold":float} if name=="folds" else None)
            return frame[frame.trial.isin(ARMS)].reset_index(drop=True)
        current,old = load(ROOT),load(OLD)
        if name=="folds":
            assert len(current)==500 and (current.threshold==old.threshold).all()
            # Exact ties at the tune cutoff can change TP across CPU builds.
            assert (current.fp==old.fp).all() and (current.tp-old.tp).abs().max()<=1
            current,old = [x.query("part=='held'") for x in (current,old)]
        pd.testing.assert_frame_equal(current,old,atol=1e-10,rtol=0)


def test_audit():
    profile = pd.read_csv(ROOT/"profile.csv")
    assert len(profile)==160
    cols = ["n","sensitive","form","small","incomplete","sparse","redirect"]
    idx = ["scope","state","label"]
    totals = profile.query("cell==-1").set_index(idx).sort_index()
    pd.testing.assert_frame_equal(totals[cols],profile.query("cell>=0").groupby(idx)[cols].sum())
    assert totals.loc[("all","absent",1),"n"]==1307
    assert totals.loc[("all","absent",0),"n"]==270
    assert not totals.loc["unflagged",["small","incomplete","sparse"]].to_numpy().any()
    effects = pd.read_csv(ROOT/"effects.csv")
    keys = ["seed","state","trial"]
    cols = ["rescued","lost","fixed","added","n"]
    a = effects.query("scope=='all'").set_index(keys).sort_index()
    pd.testing.assert_frame_equal(a[cols],effects.query("scope in ['unflagged','flagged']").groupby(keys)[cols].sum())
    ref = pd.read_csv(ROOT/"states.csv").replace({"state":{"no_target":"absent"}}).set_index(keys)
    pd.testing.assert_frame_equal(a[cols],ref.loc[a.index,cols])
    m = pd.read_csv(ROOT/"matched.csv")
    assert len(m)==120 and (m.left_used<=m.left).all() and (m.right_used<=m.right).all()
    np.testing.assert_allclose(m.exposed-m.control,m.gap,atol=1e-12)
