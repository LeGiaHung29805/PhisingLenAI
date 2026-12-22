import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.training.audit_043 import paired043
from phisingml.training.stage_043 import build

ROOT = Path("reports/kaggle-043")
OLD = Path("reports/kaggle-032")


def test_private_stage(tmp_path):
    out = tmp_path/"job"
    build(out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    assert not any("confirm" in s or "test" in s for s in meta["dataset_sources"])
    code = (out/"train.py").read_text()
    assert 'FACTORS = {"FULL":3}' in code
    assert 'choose(y[tune],v,limits["primary"])' in code
    assert code.index("cuts043 =")<code.index("zh = scores(held)")


def test_matched_excludes_unmatched_and_weights_by_misses():
    frame = pd.DataFrame(dict(https=[1]*7,path=[0,0,0,0,1,1,2],host=0,query=False,sub=True,
                              both_tp=[True,True,False,False,True,False,False]))
    frame["common"] = ~frame.both_tp
    row, = paired043(frame,{"x":np.array([1,3,0,0,5,0,90])})
    assert row["matched"]==3 and row["tp_mean"]==3 and row["delta"]==-3


def test_exact_replay():
    manifest = json.loads((ROOT/"sha256.json").read_bytes())
    for name,sha in manifest["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==sha
    current,old = [json.loads((p/"hyperparameters.json").read_bytes()) for p in (ROOT,OLD)]
    assert current["run"]=="043"
    for key in ("weights","variants"):
        assert current[key]["FULL"]==old[key]["FULL"]
    for name in ["FULL_splits","FULL_metrics","FULL_changes","replay"]:
        actual,expected = [pd.read_csv(p/(name+".csv")) for p in (ROOT,OLD)]
        pd.testing.assert_frame_equal(actual,expected,rtol=0,atol=1e-10)
    log = json.loads((ROOT/"kaggle-log.json").read_bytes())
    assert any("AUDIT043" in row["data"] for row in log)


def test_diagnostics():
    signals = pd.read_csv(ROOT/"signals.csv")
    missed = signals[(signals.label==1)&~signals.b022&~signals.avg]
    assert signals.n.sum()==89827 and missed.n.sum()==2995
    assert missed.loc[missed.signal==0,"n"].sum()==2307
    for name in ("strata","signatures","protocol"):
        df = pd.read_csv(ROOT/(name+".csv"))
        assert df.n.sum()==89827 and df.common.sum()==2995
        assert df.loc[df.label.eq(1),"positive_avg"].sum()==19499
        assert df.loc[df.label.eq(0),"positive022"].sum()==1272
    frame = pd.read_csv(ROOT/"attribution.csv",dtype={"model":str})
    assert frame.fold.nunique()==5 and np.allclose(frame.delta,frame.fn_mean-frame.tp_mean)
    for (model,fold),d in frame.groupby(["model","fold"]):
        assert d.matched.nunique()==1 and 0<d.matched.iloc[0]<=missed[missed.fold==fold].n.sum()
        dx = d.set_index("feature").delta
        assert np.isclose(dx.margin,dx.numeric_total+dx.grams_total)
        if model=="026":
            assert np.isclose(dx.grams_total,dx.host_grams+dx.path_grams)
