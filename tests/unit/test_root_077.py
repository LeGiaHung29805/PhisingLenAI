import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.training.root_077 import ARMS, features77, report77, weights77
from phisingml.training.stage_077 import build


REPORT = Path("reports/kaggle-077")


def test_only_training_roots_and_explicit_flag():
    a = np.zeros((6,28))
    a[:,3] = [1,1,1,5,1,5]
    a[:,5] = 1
    a[:,4] = [0,8,0,0,0,0]
    a[:,21] = [1,0,0,1,1,0]
    y = np.array([0,0,1,0,1,1])
    w = np.array([1,1,1,1,1,3],dtype=float)
    w /= w.mean()
    orig = a.copy()
    for factor,mask in ARMS.values():
        weights = weights77(w,y,a,factor)
        assert np.isclose(weights.mean(),1)
        np.testing.assert_allclose(weights/weights[2],[factor,factor,1,1,1,3])
        for flip in (False,True):
            z = features77(a,mask,flip)
            expected = np.zeros(6) if mask else (1-a[:,21] if flip else a[:,21])
            np.testing.assert_array_equal(z[:,21],expected)
            np.testing.assert_array_equal(np.delete(z,21,axis=1),np.delete(a,21,axis=1))
    np.testing.assert_array_equal(orig,a)


def test_decision_accounting():
    y = np.array([0,0,1,1,1])
    p = np.array([.6,.1,.4,.7,.8])
    r = report77(y,p,p>=.5)
    assert r["tp"]==2 and r["tn"]==r["fp"]==r["fn"]==1
    assert r["fpr"]==.5 and r["recall"]==2/3
    assert report77(y[:2],p[:2],p[:2]>=.5)["recall"] is None


def test_kaggle_job(tmp_path):
    build(tmp_path)
    meta = json.loads((tmp_path/"kernel-metadata.json").read_bytes())
    assert meta["kernel_sources"]==["thomastedison/phisinglenai-replay-075b"]
    assert not any(k in name for name in meta["dataset_sources"] for k in ("comp","external","context"))
    assert not meta["enable_internet"] and meta["is_private"]
    pins = json.loads((REPORT/"sha256.json").read_bytes())
    assert hashlib.sha256((tmp_path/"train.py").read_bytes()).hexdigest()==pins["script_lf"]
    for name,sha in pins["files"].items():
        assert hashlib.sha256((REPORT/name).read_bytes()).hexdigest()==sha


def test_replay_thresholds_and_folds():
    df = pd.read_csv(REPORT/"folds.csv")
    ref = pd.read_csv("reports/kaggle-076/replay.csv").query("route in ['B1','W50']")
    keys = ["route","seed","fold"]
    assert set(df.arm)==set(ARMS) and len(df)==200
    for tag,rows in df.groupby("arm"):
        fields = ["threshold","n"]+(["tp","fp","tn","fn"] if tag=="BASE" else [])
        pd.testing.assert_frame_equal(rows.set_index(keys)[fields].sort_index(),
                                      ref.set_index(keys)[fields].sort_index(),check_dtype=False,check_exact=True)
    cal = pd.read_csv(REPORT/"calibration.csv")
    assert len(cal)==100 and not cal.duplicated(["seed","fold","arm"]).any()
    assert cal.iterations.between(1,1999).all()
    fits = pd.read_csv(REPORT/"history.csv")
    assert fits.sha256.nunique()==4 and (fits.trees==400).all() and (fits.svm_iter<5000).all()


def test_paired_metrics():
    d = pd.read_csv(REPORT/"metrics.csv")
    keys = ["route","seed","subset"]
    assert len(d)==440 and not d.duplicated(["arm",*keys]).any()
    assert (d.n==d.tp+d.fp+d.tn+d.fn).all()
    np.testing.assert_allclose(d.recall,d.tp/(d.tp+d.fn))
    np.testing.assert_allclose(d.fpr,d.fp/(d.fp+d.tn))
    assert (d.query("subset=='html'").n==10787).all()
    assert (d.query("arm in ['MASK','BOTH']").flip_rate==0).all()
    ref = d.query("arm=='BASE'").set_index(keys)
    for _,rows in d.groupby("arm"):
        s = rows.set_index(keys).reindex(ref.index)
        assert (s.fp-ref.fp==s.fp_new-s.fp_fixed).all()
        assert (s.tp-ref.tp==s.tp_new-s.tp_lost).all()
    old = pd.read_csv("reports/kaggle-076/metrics.csv").query("source=='all' and route in ['B1','W50']")
    for col in ("tp","fp","tn","fn"):
        pd.testing.assert_series_equal(ref.xs("html",level="subset")[col].sort_index(),
                                       old.set_index(["route","seed"])[col].sort_index())


def test_registered_decision():
    from phisingml.training.report_077 import summarize
    result = summarize(pd.read_csv(REPORT/"metrics.csv"))
    pd.testing.assert_frame_equal(result,pd.read_csv(REPORT/"summary.csv"))
    for _,s in result.groupby("route"):
        base = s[s.arm=="BASE"].iloc[0]
        for row in s.itertuples():
            assert row.improves==bool(row.root_fpr<base.root_fpr and row.https_path_recall>=base.https_path_recall
                                      and row.fpr<=base.fpr and row.fpr<.02 and row.recall>=max(.8,base.recall))
