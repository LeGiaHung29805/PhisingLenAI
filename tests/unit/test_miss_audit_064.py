import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.training.miss_audit_064 import weights, cohorts64
from phisingml.training.stage_064 import build

ROOT = Path("reports/kaggle-064")
OLD = ROOT.parent/"kaggle-063"
ARMS = ["base","add_usable_links","bin_split"]


def test_cohort_exclusion():
    y = np.array([1,1,1,1,0,0])
    g = np.array([0,0,1,2,0,3])
    a = np.array([[0,1,1,1,1,0],[0,1,1,0,0,0]],bool)
    groups = cohorts64(y,g,a,a)
    assert [np.flatnonzero(v).tolist() for v in groups.values()]==[[0],[2],[5]]


def test_matching_support():
    g = np.array([0,0,1,2,3,4,5,6,7])
    st = np.array([0,0,1,2,0,1,0,1,1])
    masks = [np.isin(g,ids) for ids in ([0,1,2],[3,4],[5,6,7])]
    for equal in (False,True):
        for w in weights(g,st,masks,equal):
            np.testing.assert_allclose(np.bincount(st,weights=w),[1 if equal else 2,1,0])


def test_job(tmp_path):
    out = tmp_path/"job"
    build(out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    code = (out/"misses.py").read_text()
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


def test_attribution_and_counts():
    hist = pd.read_csv(ROOT/"history.csv").query("trial=='base'")
    assert len(hist)==25 and (hist.shap_error<1e-6).all() and (hist.platt_slope>0).all()
    profiles = pd.read_csv(ROOT/"cohort_profile.csv")
    allrows = profiles.query("cell==-1").set_index("cohort")
    cases = allrows.loc["miss"]
    assert cases.n==327 and cases.groups==206
    assert cases.no_anchor+cases.no_target+cases.usable==327
    assert cases.overlap063<=cases.absent
    assert cases.far_signal<=cases.far
    assert cases.base_W25_3==0 and cases.bin_split_W25_3==8
    for field in ["n","redirect","sensitive","brand","far","none5","overlap063"]:
        assert (profiles.query("cell>=0").groupby("cohort")[field].sum()==allrows[field].sort_index()).all()
    patterns = pd.read_csv(ROOT/"patterns.csv")
    assert patterns.query("cohort=='miss' and pattern==0").n.item()==cases.none5
    assert patterns.query("cohort=='miss'").far.sum()==cases.far
    table = pd.read_csv(ROOT/"contrasts.csv")
    assert len(table)==9
    for mode in ("rows","groups"):
        sub = table[table["mode"]==mode]
        assert sub.strata.nunique()==1
        np.testing.assert_allclose(sub.mass,sub.mass.iloc[0])
    phi = table.filter(regex="^phi_")
    assert phi.shape[1]==62
    for lo,hi,k in [(0,28,"url"),(28,52,"html"),(52,62,"consistency")]:
        np.testing.assert_allclose(phi.iloc[:,lo:hi].sum(axis=1),table["shap_"+k],atol=1e-10)
