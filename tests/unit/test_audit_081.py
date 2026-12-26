import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.training.audit_081 import compare81,cross81,rank81
from phisingml.training.stage_081 import build,evidence

ROOT = Path("reports/kaggle-081")


def test_overlap_and_empty_class():
    ids = np.array([1,2,1,2])
    assert cross81(ids,[[0,1],[2,3]])==2
    assert cross81(ids,[[0,2],[1,3]])==0
    assert compare81(np.ones(2),np.array([False,True]))["fpr"] is None


def test_script_and_pins(tmp_path):
    build(tmp_path)
    meta = json.loads((tmp_path/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"]
    assert meta["kernel_sources"]==["thomastedison/phisinglenai-replay-075b",
                                    "thomastedison/phisinglenai-https-root-079"]
    assert not any("comp" in k or "external" in k for k in meta["dataset_sources"])
    pins = json.loads((ROOT/"sha256.json").read_bytes())
    assert hashlib.sha256((tmp_path/"source.py").read_bytes()).hexdigest()==pins["script_lf"]
    for f,v in pins["files"].items():
        assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==v


def test_exposure_and_split_history():
    s = pd.read_csv(ROOT/"splits.csv")
    assert len(s)==25 and not s.duplicated(["seed","fold"]).any()
    assert (s[["original","merged","bridge","html","visible","dom"]]==0).all().all()
    assert (s.filter(regex="^old_").sum(axis=1)==s.n).all()
    assert (s.groupby("seed").n.sum()==10889).all()
    assert (s.old_tune>0).all() and s.old_tune.sum()==5457
    assert (s.linked_tune>=s.old_tune).all()
    d = pd.read_csv(ROOT/"exposure.csv").query("route=='W50'")
    assert d.query("subset=='tune'").n.sum()==5404
    assert d.query("subset=='held_only'").n.sum()==9078
    assert (d.query("subset in ['learn','cal','tune','held']").groupby("seed").n.sum()==10787).all()
    cfg = json.loads((ROOT/"config081.json").read_bytes())
    assert cfg["group_overlap"]==cfg["identical_features"]==cfg["fits"]==0


def test_bias_replay_and_sensitivity():
    d = pd.read_csv(ROOT/"bias.csv")
    keys = ["route","seed","subset"]
    assert not d.duplicated(keys).any()
    assert (d.positive+d.negative==d.n).all()
    np.testing.assert_allclose(d.fpr,d.fp/d.negative)
    np.testing.assert_allclose(d.recall,d.tp/d.positive)
    base = d.query("subset=='all'").set_index(["route","seed"])
    prior = pd.read_csv("reports/kaggle-079/metrics.csv").query("arm=='ROOT' and subset=='html'").set_index(["route","seed"])
    cols = ["tp","fp","n"]
    pd.testing.assert_frame_equal(base[cols].sort_index(),prior[cols].sort_index())
    sensitivity = pd.read_csv(ROOT/"sensitivity.csv")
    joined = sensitivity.merge(d,on=keys,suffixes=("","_base"),validate="many_to_one")
    assert len(joined)==2*len(d)
    assert (joined.changed==joined.up+joined.down).all()
    assert (joined.tp+joined.fp-joined.tp_base-joined.fp_base==joined.up-joined.down).all()
    expected = pd.DataFrame(rank81(evidence()["ARMS81"]))
    pd.testing.assert_frame_equal(expected,pd.read_csv(ROOT/"ranking.csv"))
    history = pd.read_csv(ROOT/"historical.csv")
    assert len(history)==100 and (history.groupby(["route","fold","seed"]).threshold.nunique()==1).all()
