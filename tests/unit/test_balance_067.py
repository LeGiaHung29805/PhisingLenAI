import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from phisingml.training.balance_067 import balance67, match67
from phisingml.training.stage_067 import build

ROOT = Path("reports/kaggle-067")
OLD = ROOT.parent/"kaggle-066/html"
COLS = ["n","tp","fp","tn","fn"]


@pytest.mark.parametrize("mode",["lang","url","joint"])
def test_balance(mode):
    labels = np.repeat([0,1],6)
    language = np.tile([0,0,0,0,1,-1],2)
    cell = np.tile([3,3,3,3,0,1],2)
    for baseline in [None,np.array([1.,1.,1.,1.,1.,1.,1.,1.,1.,1.,3.,3.])]:
        raw = np.ones(12) if baseline is None else baseline
        w = balance67(labels,language,cell,mode,baseline)
        for y in (0,1):
            np.testing.assert_allclose(w[labels==y].sum(),raw[labels==y].sum())
        assert w[4]>w[0] and w[10]/raw[10]>w[6]/raw[6]
        if mode!="url":
            np.testing.assert_array_equal(w[language<0],raw[language<0])
        assert balance67(labels,language,cell,"base",baseline) is baseline


def test_match_groups():
    g = np.repeat(np.arange(6),2)
    y = np.array([0,1]*5+[0,0])
    full = np.array([True]*9+[False]*3)
    keep = g<2
    for seed in range(10):
        selected,n = match67(np.arange(12),g,y,full,keep,seed)
        assert n==len(set(g[selected])-{0,1})
        assert np.array_equal(np.flatnonzero(np.isin(g,g[selected])),selected)
        assert y[selected].sum()==2 and full[selected].sum()==len(selected)==4


def test_stage(tmp_path):
    folder = tmp_path/"job"
    build(folder)
    meta = json.loads((folder/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    script = (folder/"balance.py").read_text()
    assert "def decisions(" not in script and "hold011" not in script
    assert 'filters=[("split","=","train")]' in script
    assert "sample_weight=wh" in script and "w = balance67(y[train]" in script
    assert hashlib.sha256(script.replace("\n","\r\n").encode()).hexdigest()==(
        "d1633f75cfa8dcac382e7cab47c15e016bb38b72e16f71944cf6cc86c8646e91")


def test_outputs():
    sha = json.loads((ROOT/"sha256.json").read_bytes())
    assert set(sha["files"])=={"comparison.csv","folds.csv","history.csv","hyperparameters.json",
                               "kaggle-log.json","metrics.csv","splits.csv"}
    for name,expected in sha["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected
    assert sha["script"]=="d1633f75cfa8dcac382e7cab47c15e016bb38b72e16f71944cf6cc86c8646e91"
    h = pd.read_csv(ROOT/"history.csv")
    assert len(h)==150 and h.groupby(["seed","mode","fold"]).size().eq(1).all()
    assert (h.trees==400).all() and (h.cb_iter==180).all()
    s = pd.read_csv(ROOT/"splits.csv")
    assert len(s)==600
    key = ["seed","fold","role"]
    restricted = s["mode"].isin(["english","matched"])
    train = s.role.isin(["learn","cal"])
    assert s[~restricted|~train].groupby(key).sha256.nunique().eq(1).all()
    assert s[restricted].groupby(key)[["groups","n","positive"]].nunique().eq(1).all().all()
    assert s[train&(s["mode"]=="english")][["other","missing"]].eq(0).all().all()
    assert s[train&(s["mode"]=="matched")].swapped.gt(0).all()
    ref = pd.read_csv(OLD/"splits.csv").query("mode=='base'")
    pd.testing.assert_frame_equal(s.query("mode=='base'")[ref.columns].reset_index(drop=True),
                                  ref.reset_index(drop=True))


def test_frozen_scores():
    f = pd.read_csv(ROOT/"folds.csv")
    old = pd.read_csv(OLD/"folds.csv")
    lock = old.query("mode=='base' and cohort=='pilot'")[["seed","fold","route","threshold"]]
    assert len(f)==len(f.merge(lock,validate="many_to_one"))==1400
    for new,prior in [("base","base"),("english","non_en")]:
        one = f[f["mode"]==new].reset_index(drop=True)
        two = old[old["mode"]==prior].reset_index(drop=True)
        pd.testing.assert_frame_equal(one.drop(columns="mode"),two.drop(columns="mode"))
    metrics = pd.read_csv(ROOT/"metrics.csv").query("subset=='all'")
    keys = ["seed","mode","cohort","route"]
    pd.testing.assert_frame_equal(f.groupby(keys)[COLS].sum(),metrics.set_index(keys)[COLS].sort_index())
    assert metrics.groupby(["cohort","route"]).n.nunique().eq(1).all()
