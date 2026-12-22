import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from phisingml.training.stage_041 import build
from phisingml.training.weights_041 import paired, source_weights

ROOT = Path("reports/kaggle-041")
OLD = Path("reports/kaggle-040")


def test_balanced_odd_total():
    src = np.array(["ph","vn","ph","ph","ph"])
    params,info = source_weights(src,"balanced")
    assert params["sample_weight"].tolist()==[.625,2.5,.625,.625,.625]
    assert info["ph_total"]==info["vn_total"]==2.5
    assert source_weights(src,"natural")[0]=={}
    with pytest.raises(ValueError):
        source_weights(src[:1],"balanced")


def test_decision_changes():
    rows = list(paired(np.array(["ph","vn"]),np.array([1,0]),np.array([True,False]),
                       np.array([False,True]),np.array([False,True])))
    assert sum(row["to_negative"] for row in rows)==1
    assert sum(row["to_positive"] for row in rows)==2


def test_private_stage(tmp_path):
    out = tmp_path/"job"
    build(out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    assert meta["kernel_sources"]==["thomastedison/phisinglenai-hostname-039"]
    code = (out/"audit.py").read_text()
    assert code.count("y[train],**params)")==2
    assert "calibrator().fit(z,y[cal])" in code
    assert 'assert cfg["split_hash"]==EXPECTED' in code


def test_replay_and_mass():
    hashes = json.loads((ROOT/"sha256.json").read_bytes())
    for name,digest in hashes["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    new,old = [json.loads((p/"hyperparameters.json").read_bytes()) for p in (ROOT,OLD)]
    for key in ("split_hash","inputs","params","components","columns","tfidf","calibrator"):
        assert new[key]==old[key]
    log = json.loads((ROOT/"kaggle-log.json").read_bytes())
    assert any("COMPLETE" in row["data"] for row in log)
    splits = pd.read_csv(ROOT/"splits.csv")
    assert len(splits)==10 and set(splits["mode"])=={"natural","balanced"}
    assert (splits.groupby("fold")[["train","valid","cal","ph_rows","vn_rows","columns"]].nunique()==1).all().all()
    assert (splits.cut==splits[["ph_limit","vn_limit"]].max(axis=1)).all()
    for s in ("ph","vn"):
        expected = np.where(splits["mode"]=="natural",splits[s+"_rows"],splits.train/2)
        assert np.allclose(splits[s+"_total"],expected)
        assert np.allclose(splits[s+"_weight"]*splits[s+"_rows"],expected)
    history = pd.read_csv(ROOT/"history.csv")
    assert len(history)==40
    for _,steps in history.groupby(["mode","fold"]):
        assert steps.trees.tolist()==[100,200,300,400]
    data,ref = [pd.read_csv(p/"metrics.csv") for p in (ROOT,OLD)]
    cols = ["tp","fp","tn","fn"]
    index = ["source","fold","view"]
    def counts(df,mode):
        return df[df["mode"]==mode].set_index(index)[cols].sort_index()
    pd.testing.assert_frame_equal(counts(data,"natural"),counts(ref,"both"))
    assert np.allclose(data.recall,data.tp/(data.tp+data.fn))
    assert np.allclose(data.fpr,data.fp/(data.tn+data.fp))
    for _,d in data.groupby(["mode","source"]):
        assert set(d.fold)=={-1,0,1,2,3,4}
        assert (d[d.fold>=0][cols].sum()==d[(d.fold==-1)&(d.view=="all")][cols].iloc[0]).all()
    delta = counts(data,"balanced")-counts(data,"natural")
    for row in pd.read_csv(ROOT/"changes.csv").itertuples():
        assert row.n==row.to_positive+row.to_negative+row.unchanged
        assert delta.loc[(row.source,-1,row.view),"tp" if row.label else "fp"]==row.to_positive-row.to_negative
    profiles = pd.read_csv(ROOT/"profiles.csv")
    assert len(profiles)==120 and profiles.ap.between(0,1).all()
    assert (np.diff(profiles[["q05","q50","q95","q98","q99"]],axis=1)>=0).all()
