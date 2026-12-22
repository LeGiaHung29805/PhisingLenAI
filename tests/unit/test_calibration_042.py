import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.training.stage_042 import build

ROOT = Path("reports/kaggle-042")
OLD = Path("reports/kaggle-041")


def test_stage(tmp_path):
    out = tmp_path/"job"
    build(out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    assert meta["kernel_sources"]==["thomastedison/phisinglenai-hostname-039"]
    code = (out/"audit.py").read_text()
    assert code.count("y[train],**params)")==2
    assert "logisticregression__sample_weight" in code
    assert 'calibrate(mode,z,raw,y[cal],src[cal])' in code
    assert 'assert cfg["split_hash"]==EXPECTED' in code
    assert code.index("z,raw,base_info = fit")<code.index("for mode in arms:")


def test_shared_scores_and_calibration():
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
    same = ["cal_sha","valid_sha","train","cal","valid","columns","svm_iter","ph_rows","vn_rows"]
    assert (splits.groupby("fold")[same].nunique()==1).all().all()
    assert (splits.cut==splits[["ph_limit","vn_limit"]].max(axis=1)).all()
    for s in ("ph","vn"):
        assert np.allclose(splits[s+"_total"],splits.train/2)
        rows = splits["cal_"+s+"_rows"]
        target = np.where(splits["mode"]=="natural",rows,splits.cal/2)
        assert np.allclose(splits["cal_"+s+"_total"],target)
        assert np.allclose(splits["cal_"+s+"_weight"]*rows,target)
        assert (50*splits[s+"_cal_fp"]<splits[s+"_cal_neg"]).all()
    history = pd.read_csv(ROOT/"history.csv")
    assert len(history)==20
    for _,steps in history.groupby("fold"):
        assert steps.trees.tolist()==[100,200,300,400]
    profiles = pd.read_csv(ROOT/"profiles.csv")
    raw = profiles[profiles.channel!="calibrated"]
    assert len(raw)==80 and len(raw.drop(columns="mode").drop_duplicates())==40


def test_replay_and_changes():
    data,ref = [pd.read_csv(p/"metrics.csv") for p in (ROOT,OLD)]
    cols = ["tp","fp","tn","fn"]
    index = ["source","fold","view"]
    def counts(df,mode):
        return df[df["mode"]==mode].set_index(index)[cols].sort_index()
    pd.testing.assert_frame_equal(counts(data,"natural"),counts(ref,"balanced"))
    assert np.allclose(data.recall,data.tp/(data.tp+data.fn))
    assert np.allclose(data.fpr,data.fp/(data.tn+data.fp))
    assert data[["ece","brier","pr_auc"]].apply(lambda col:col.between(0,1)).all().all()
    for _,d in data.groupby(["mode","source"]):
        assert set(d.fold)=={-1,0,1,2,3,4}
        assert (d[d.fold>=0][cols].sum()==d[(d.fold==-1)&(d.view=="all")][cols].iloc[0]).all()
    delta = counts(data,"balanced")-counts(data,"natural")
    for row in pd.read_csv(ROOT/"changes.csv").itertuples():
        assert row.n==row.to_positive+row.to_negative+row.unchanged
        assert delta.loc[(row.source,-1,row.view),"tp" if row.label else "fp"]==row.to_positive-row.to_negative
