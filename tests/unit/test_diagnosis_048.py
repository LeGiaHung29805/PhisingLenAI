import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.training.diagnosis_048 import concentration, diagnose, resample, describe
from phisingml.training.stage_048 import build

ROOT = Path("reports/kaggle-048")


def test_group_draw_and_denominator():
    g = np.array([1,1,2,2,2,3,4])
    for ix in resample(g,np.random.default_rng(48),50):
        times = np.bincount(ix,minlength=len(g))
        assert times[0]==times[1] and times[2]==times[3]==times[4]
        assert times[[0,2,5,6]].sum()==4
    y = np.array([0,0,0,0,0,0,1])
    p = np.array([1,0,1,0,0,1,1],bool)
    r = concentration(y,p,g)
    assert r["top_neg"]==1 and r["fp_groups"]==3 and r["fpr_without_top"]==2/5
    assert describe([(1,50,2,3,.5,.5),(1,51,2,3,.4,.6)])["over"]==1


def test_held_labels_do_not_affect_thresholds():
    rng = np.random.default_rng(17)
    y = np.tile([0,1],320)
    g = np.arange(len(y))//2
    full = np.arange(len(y))%7!=0
    z = rng.random((len(y),2))
    z[~full,1] = np.nan
    raw,rows = diagnose(y,g,full,z,400,47,2,25)
    y[400:] = 1-y[400:]
    alt,changed = diagnose(y,g,full,z,400,47,2,25)
    for name in raw:
        np.testing.assert_array_equal(raw[name][2],alt[name][2])
    for left,right in zip(rows,changed):
        for key in left:
            if "threshold" in key:
                assert left[key]==right[key]
        if left["mode"]=="groups":
            assert left["threshold_lo"]==left["threshold_hi"]


def test_private_kernel(tmp_path):
    out = tmp_path/"job"
    build(out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["kernel_sources"]
    code = (out/"diagnosis.py").read_text()
    assert "hold011" not in code and "pilot_validation(" not in code
    sha = json.loads((ROOT/"sha256.json").read_bytes())
    assert hashlib.sha256(code.replace("\n","\r\n").encode()).hexdigest()==sha["script"]
    for name,value in sha["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value
    assert any("DONE" in r["data"] for r in json.loads((ROOT/"kaggle-log.json").read_bytes()))
    hist = pd.read_csv(ROOT/"history.csv")
    assert len(hist)==25 and (hist.cb_iter==180).all() and (hist.trees==400).all()


def test_replay_and_recurrence():
    old = ROOT.parent/"kaggle-047"
    for file in ("splits.csv","folds.csv"):
        ref = pd.read_csv(old/file).query("seed!=0")
        if file=="folds.csv":
            ref = ref.query("budget==15")
        actual = pd.read_csv(ROOT/file)
        pd.testing.assert_frame_equal(actual,ref[actual.columns].reset_index(drop=True),rtol=0,atol=1e-10)
    hits = pd.read_csv(ROOT/"concentration.csv")
    assert len(hits)==50
    held = actual.query("part=='held' and route!='B1'")
    np.testing.assert_array_equal(hits.fp,held.fp)
    assert ((hits.fp_groups<=hits.fp)&(hits.max_fp<=hits.top5_fp)&(hits.top5_fp<=hits.fp)).all()
    rec = pd.read_csv(ROOT/"recurrence.csv")
    assert (rec.fp>=rec.appearances*rec.groups).all()
    pd.testing.assert_series_equal(rec.groupby("route").fp.sum(),hits.groupby("route").fp.sum())
    sim = pd.read_csv(ROOT/"sensitivity.csv")
    assert len(sim)==100 and (sim.reps==1000).all() and sim.over.between(0,1000).all()
    assert (sim.query("mode=='groups'").threshold_sd<1e-12).all()


def test_comparison():
    from phisingml.training.report_048 import compare

    df = compare(ROOT)
    pd.testing.assert_frame_equal(df,pd.read_csv(ROOT/"comparison.csv"))
    assert df[df.violation].groupby("route").size().to_dict()=={"W25":6,"W50":5}
