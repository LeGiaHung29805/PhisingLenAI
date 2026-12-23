import hashlib
import json
from pathlib import Path

import pandas as pd
import numpy as np

from phisingml.training.mining_069 import inner69, weights69
from phisingml.training.stage_069 import build

ROOT = Path("reports/kaggle-069")
OLD = ROOT.parent/"kaggle-068"
COLS = ["n","tp","fp","tn","fn"]


def test_nested_groups():
    groups = np.repeat(np.arange(60),3)
    rows = np.arange(12,150)
    scores = []
    for j,fit,cal,out in inner69(rows,groups,69):
        blocks = [set(groups[x]) for x in (fit,cal,out)]
        assert all(blocks) and sum(map(len,blocks))==len(set(groups[rows]))
        assert set.union(*blocks)==set(groups[rows])
        scores.extend(out)
    assert sorted(scores)==rows.tolist()


def test_noise_filter_class_mass_and_cap():
    labels = np.array([1,1,1,1,1,0,0,0,0,0,1])
    groups = np.array([1,1,2,3,4,4,5,6,7,8,9])
    full = np.arange(len(labels))!=10
    z = np.repeat(np.array([.1,.2,.3,.01,.2,.9,.9,.99,.2,.1,.2])[:,None],2,axis=1)
    z[-1,1] = np.nan
    weights,info = weights69(labels,groups,full,z,69)
    assert (info["positive"],info["negative"],info["mixed"],info["extreme"])==(3,1,2,2)
    assert info["common"]==4 and info["groups"]==3
    w = weights["hard"]
    assert w[0]==w[1] and w[0]<w[2] and w[3]==w[4] and w[5]==w[7]==w[8]
    np.testing.assert_allclose((w[:3]/w[3]),[1.5,1.5,2])
    for label in [0,1]:
        m = labels[full]==label
        for arm in weights.values():
            assert len(arm)==full.sum() and arm.max()<=2
            np.testing.assert_allclose(arm[m].mean(),1)
        np.testing.assert_array_equal(np.sort(weights["shuffle"][m]),np.sort(w[m]))
    assert (weights["negative"][:5]==1).all() and (weights["positive"][5:]==1).all()


def test_no_hard_examples():
    y = np.array([0,1,0,1])
    weights,info = weights69(y,np.arange(4),np.ones(4,bool),np.full((4,2),.5),1)
    assert info["groups"]==0
    assert all((w==1).all() for w in weights.values())


def test_provenance(tmp_path):
    folder = tmp_path/"job"
    build(folder)
    meta = json.loads((folder/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    code = (folder/meta["code_file"]).read_text()
    assert "def decisions(" not in code and "hold011" not in code
    assert 'filters=[("split","=","train")]' in code
    sha = json.loads((ROOT/"sha256.json").read_bytes())
    assert hashlib.sha256(code.replace("\n","\r\n").encode()).hexdigest()==sha["script"]
    assert set(sha["files"])=={"inner.csv","mining.csv","coverage.csv","folds.csv","history.csv",
                               "hyperparameters.json","kaggle-log.json","metrics.csv","splits.csv"}
    for name,expected in sha["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected
    cfg = json.loads((ROOT/"hyperparameters.json").read_bytes())
    assert cfg["brands"]==json.loads((OLD/"brands068.json").read_bytes())


def test_replay_and_cuts():
    s = pd.read_csv(ROOT/"splits.csv")
    old = pd.read_csv(OLD/"splits.csv")
    pd.testing.assert_frame_equal(s,old[s.columns].reset_index(drop=True))
    f = pd.read_csv(ROOT/"folds.csv")
    locked = pd.read_csv(OLD/"folds.csv")
    key = ["seed","fold","route","threshold"]
    assert len(f)==len(f.merge(locked.query("mode=='base'")[key],validate="many_to_one"))==475
    q = "mode in ['base','heading']"
    pd.testing.assert_frame_equal(f.query(q).sort_values(key+["mode"]).reset_index(drop=True),
                                  locked.query(q)[f.columns].sort_values(key+["mode"]).reset_index(drop=True))
    history = pd.read_csv(ROOT/"history.csv")
    assert len(history)==225 and history.cb_iter.eq(180).all()
    assert history.query("mode=='inner'").groupby(["seed","fold"]).size().eq(3).all()
    assert history.query("mode!='inner'").groupby(["seed","fold","mode"]).size().eq(1).all()
    assert history.query("mode in ['positive','negative','hard','shuffle','base']")["columns"].eq(62).all()


def test_paired_counts():
    scores = pd.read_csv(ROOT/"metrics.csv")
    keys = ["seed","mode","route"]
    f = pd.read_csv(ROOT/"folds.csv")
    pd.testing.assert_frame_equal(f.groupby(keys)[COLS].sum(),
                                  scores.query("subset=='all'").set_index(keys)[COLS].sort_index())
    baseline = scores[scores["mode"]=="base"]
    paired = scores.merge(baseline,on=["seed","route","subset"],suffixes=("","_ref"),validate="many_to_one")
    assert len(paired)==len(scores)
    assert (paired.tp-paired.tp_ref==paired.rescued-paired.lost).all()
    assert (paired.fp-paired.fp_ref==paired.added-paired.fixed).all()
    assert paired.query("subset=='fallback'")[["rescued","lost","added","fixed"]].eq(0).all().all()
    coverage = pd.read_csv(ROOT/"coverage.csv").set_index("subset")
    assert coverage.loc["either","n"]+coverage.loc["neither","n"]==10787
    assert coverage.loc["all","n"]==10889


def test_mining_coverage():
    keys = ["seed","fold"]
    learn = pd.read_csv(ROOT/"splits.csv").query("role=='learn'").set_index(keys)
    inner = pd.read_csv(ROOT/"inner.csv")
    assert len(inner)==225
    for col in ["n","groups"]:
        pd.testing.assert_series_equal(inner.query("role=='score'").groupby(keys)[col].sum(),learn[col])
        for j in range(1,4):
            pd.testing.assert_series_equal(inner[inner.inner==j].groupby(keys)[col].sum(),learn[col])
    mining = pd.read_csv(ROOT/"mining.csv").set_index(keys)
    pd.testing.assert_series_equal(mining.n,learn.n)
    assert (mining.positive+mining.negative==mining.common+mining.disagree).all()
    assert (mining.positive+mining.negative+mining.excluded<=mining.html).all()
