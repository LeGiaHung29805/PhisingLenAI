import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.training.links_062 import BLOCKS, EXTRA, encode, novel
from phisingml.training.stage_062 import build
from phisingml.training.summary_062 import summarize, compare

ROOT = Path("reports/kaggle-062")
OLD = ROOT.parent/"kaggle-061"


def test_encoding():
    dom = np.zeros((11,21),np.float32)
    dom[:,4] = [0,1,2,5,6,20,21,100,101,101,0]
    dom[2,5] = .5
    dom[-1] = np.nan
    x = encode(dom,np.arange(11)<10)
    assert np.isnan(x[-1]).all()
    np.testing.assert_array_equal(x[:-1,22],[0,1,2,2,3,3,4,4,5,5])
    np.testing.assert_array_equal(x[:3,23],[-1,0,.5])
    np.testing.assert_array_equal(x[:3,21],[0,1,1])
    assert len(BLOCKS)==8 and BLOCKS["bin_split"]==(22,23)


def test_unseen_counts():
    dom = np.zeros((7,21))
    dom[:,4] = [3,6,3,0,4,4,6]
    full = np.array([1,0,1,1,1,1,1],bool)
    mask = novel(dom,full,np.arange(2),np.arange(2,7))
    np.testing.assert_array_equal(mask,[False,False,True,True,True])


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
    assert len(hist)==225 and (hist.cb_iter==180).all()
    assert hist.groupby(["seed","fold"]).trial.nunique().eq(9).all()
    names = json.loads((ROOT/"hyperparameters.json").read_bytes())["dom"]["names"]+EXTRA
    for trial,cols in BLOCKS.items():
        assert hist[hist.trial==trial].extras.eq("|".join(names[i] for i in cols)).all()


def test_replay():
    pd.testing.assert_frame_equal(pd.read_csv(ROOT/"splits.csv"),pd.read_csv(OLD/"splits.csv"))
    for name in ("metrics","slices","misses","repeated"):
        def load(folder):
            frame = pd.read_csv(folder/(name+".csv"))
            return frame[frame.trial.isin(["base","Navigation","add_usable_links"])].reset_index(drop=True)
        pd.testing.assert_frame_equal(load(ROOT),load(OLD),atol=1e-10,rtol=0)
    def folds(folder):
        return pd.read_csv(folder/"folds.csv",converters={"threshold":float})
    f = folds(ROOT)
    assert len(f)==1400
    keys = ["seed","fold","part","route"]
    ref = folds(OLD).query("trial=='base'").set_index(keys)
    assert (f.threshold.to_numpy()==ref.loc[f.set_index(keys).index,"threshold"].to_numpy()).all()
    keys = ["seed","trial","route"]
    cols = ["tp","fp","tn","fn"]
    m = pd.read_csv(ROOT/"metrics.csv").set_index(keys).sort_index()
    for t in (f.query("part=='held'"),pd.read_csv(ROOT/"slices.csv")):
        pd.testing.assert_frame_equal(t.groupby(keys)[cols].sum(),m[cols])


def test_diagnostics():
    x = pd.read_csv(ROOT/"states.csv")
    keys = ["seed","trial"]
    cols = ["tp","fp","tn","fn","rescued","lost","added","fixed"]
    total = x.query("state=='all'").set_index(keys).sort_index()
    assert len(total)==45
    for states in (["missing","usable_large","usable_small","zero_large","zero_small"],
                   ["missing"]+[f"bin_{i}" for i in range(6)]):
        pd.testing.assert_frame_equal(total[cols],x[x.state.isin(states)].groupby(keys)[cols].sum())
    assert not x.query("state=='missing'")[cols[4:]].to_numpy().any()
    base = x[x.trial=="base"].set_index(["state","seed"])
    ref = base.loc[x.set_index(["state","seed"]).index]
    assert (x.tp-x.rescued+x.lost==ref.tp.to_numpy()).all()
    assert (x.fp-x.added+x.fixed==ref.fp.to_numpy()).all()
    assert (x.n==x[cols[:4]].sum(axis=1)).all()
    pd.testing.assert_frame_equal(compare(ROOT),pd.read_csv(ROOT/"comparisons.csv"))
    pd.testing.assert_frame_equal(summarize(ROOT),pd.read_csv(ROOT/"summary.csv",index_col=[0,1]),atol=1e-9)
