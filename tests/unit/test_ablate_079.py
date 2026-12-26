import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.training.ablate_079 import URL79,HTML79,remove79,changes79
from phisingml.training.report_079 import summarize
from phisingml.training.stage_079 import build


ROOT = Path("reports/kaggle-079")


def test_feature_partition_and_isolation():
    assert sorted(sum(URL79.values(),[]))==list(range(28))
    assert sorted(sum(HTML79.values(),[]))==list(range(28,62))
    a = np.arange(62*5).reshape(5,62)+1
    for cols in [*URL79.values(),*HTML79.values(),[]]:
        b = remove79(a,cols)
        assert not np.shares_memory(a,b)
        assert not b[:,cols].any() and (a>0).all()
        np.testing.assert_array_equal(np.delete(a,cols,axis=1),np.delete(b,cols,axis=1))
    y = np.array([0,0,1,1,1])
    b = np.array([1,0,0,1,1],bool)
    assert changes79(y,b,~b)==dict(fp_fixed=1,fp_new=1,tp_lost=2,tp_new=1)


def test_provenance_and_script(tmp_path):
    build(tmp_path)
    meta = json.loads((tmp_path/"kernel-metadata.json").read_bytes())
    assert meta["kernel_sources"]==["thomastedison/phisinglenai-replay-075b"]
    assert meta["is_private"] and not meta["enable_internet"]
    assert not any("comp" in s or "external" in s for s in meta["dataset_sources"])
    pins = json.loads((ROOT/"sha256.json").read_bytes())
    assert hashlib.sha256((tmp_path/"train.py").read_bytes()).hexdigest()==pins["script_lf"]
    for name,sha in pins["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==sha


def test_refits():
    hist = pd.read_csv(ROOT/"history.csv")
    it = pd.read_csv(ROOT/"iterations.csv")
    assert len(hist)==hist.sha256.nunique()==14
    assert len(it)==350 and not it.duplicated(["model","block","seed","fold"]).any()
    assert (it.groupby(["model","block"]).size()==25).all()
    assert (hist.query("model=='B1'").trees==400).all()
    assert (hist.query("model=='B1'").svm_iter<5000).all()
    assert (it.query("model=='B3'").cat_iter==180).all() and it.cal_iter.between(1,1999).all()


def test_paired_replay():
    df = pd.read_csv(ROOT/"metrics.csv")
    f = pd.read_csv(ROOT/"folds.csv")
    assert len(df)==33*5*10 and len(f)==33*25*2
    cols = ["tp","fp","tn","fn"]
    for d in [df,f]:
        assert (d.n==d[cols].sum(axis=1)).all()
        np.testing.assert_allclose(d.fpr,d.fp/(d.fp+d.tn))
        np.testing.assert_allclose(d.recall,d.tp/(d.tp+d.fn))
        keys = ["route","seed","subset"]+(["fold"] if "fold" in d else [])
        ref = d[d.arm=="ROOT"].set_index(keys)
        paired = d.join(ref[["tp","fp"]].add_suffix("_base"),on=keys)
        assert (paired.fp-paired.fp_base==paired.fp_new-paired.fp_fixed).all()
        assert (paired.tp-paired.tp_base==paired.tp_new-paired.tp_lost).all()
    assert (df.query("subset=='https_root'").eval("fp+tn")==967).all()
    keys = ["route","seed","subset","arm"]
    pd.testing.assert_frame_equal(f.groupby(keys)[cols].sum(),
        df.query("subset in ['html','https_root']").set_index(keys)[cols].sort_index())
    keys = ["route","seed","subset"]
    old = pd.read_csv("reports/kaggle-078/metrics.csv").query("arm=='ROOT' and subset!='all'")
    now = df.query("arm=='ROOT' and route!='B3'")
    pd.testing.assert_frame_equal(old.set_index(keys)[cols].sort_index(),now.set_index(keys)[cols].sort_index())
    cuts = pd.read_csv("reports/kaggle-076/replay.csv").query("route!='W073'")
    paired = f.merge(cuts,on=["route","seed","fold"],suffixes=("","_old"),validate="many_to_one")
    assert len(paired)==len(f) and (paired.threshold==paired.threshold_old).all()
    summary = summarize(df,f)
    pd.testing.assert_frame_equal(summary,pd.read_csv(ROOT/"summary.csv"))
    assert len(summary.query("route=='W50'"))==18
