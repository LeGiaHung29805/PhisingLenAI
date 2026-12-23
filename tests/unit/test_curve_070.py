import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from phisingml.training.curve_070 import sizes70
from phisingml.training.stage_070 import build
from phisingml.training.stage_replay_070 import build as audit

ROOT = Path("reports/kaggle-070")
COUNTS = ["n","tp","fp","tn","fn"]


def test_nested_sizes():
    groups = np.repeat(np.arange(20000),3)
    assert sizes70(groups)=={10002:"10000",30000:"30000",50001:"50000",60000:"full"}
    with pytest.raises(AssertionError):
        sizes70(np.array([1,2,1]))


def test_job(tmp_path):
    dest = tmp_path/"job"
    build(dest)
    meta = json.loads((dest/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    script = (dest/"curve.py").read_text()
    assert "hold011" not in script and "def decisions(" not in script
    assert 'filters=[("split","=","train")]' in script
    sha = json.loads((ROOT/"sha256.json").read_bytes())
    assert hashlib.sha256(script.replace("\n","\r\n").encode()).hexdigest()==sha["script"]
    audit(tmp_path/"audit")
    code = (tmp_path/"audit/replay.py").read_text()
    assert hashlib.sha256(code.replace("\n","\r\n").encode()).hexdigest()==sha["audit"]["script"]
    assert "hold011" not in code
    for name,expected in sha["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected


def test_inventory():
    info = json.loads((ROOT/"groups070.json").read_bytes())
    ref = json.loads((ROOT.parent/"scale-011.json").read_bytes())
    counts = ref["counts"]
    assert info["shards"]==56 and info["n"]==counts["source_train"]==498255
    assert info["n"]-sum(counts[k] for k in ("reserved","overlap","invalid","duplicates_or_conflicts"))==sum(
        s["n"] for s in ref["summary"].values())
    cfg = json.loads((ROOT/"hyperparameters.json").read_bytes())
    assert cfg["bridge"]==info and cfg["pool"]==77243
    fits = pd.read_csv(ROOT/"fits.csv")
    for study,limit in [("scale",89827),("transfer",77243)]:
        rows = fits[fits.study==study]
        assert rows.level.tolist()==["10000","30000","50000","full"]
        assert rows.train.iloc[-1]==limit and rows.train.is_monotonic_increasing
        assert rows.sha256.nunique()==4 and rows.groups.is_monotonic_increasing
        assert rows.trees.eq(400).all()


def test_replay_and_paired_splits():
    m = pd.read_csv(ROOT/"metrics.csv")
    a = m.query("study=='scale'")
    assert len(a)==4 and a.n.eq(4000).all() and (a.tp+a.fn).eq(910).all()
    old = pd.read_csv(ROOT.parent/"kaggle-022/metrics.csv").query("source=='validation'")
    replay = pd.read_csv(ROOT/"replay.csv")
    artifact = replay.query("name=='artifact'")
    np.testing.assert_array_equal(artifact[COUNTS].values,old[COUNTS].values)
    # Preserve the observed one-TP refit discrepancy. Never silently replace it with the artifact.
    assert a.query("level=='full'")[COUNTS].values.tolist()==[[4000,801,60,3030,109]]
    assert replay.flips.eq(replay.near_flip).all() and replay.flips.max()==1
    assert replay.max_score.max()<1e-12 and replay.threshold.nunique()==1
    assert replay.query("name=='calibration_only'").flips.item()==1
    assert replay.query("name=='refit_locked_cal'").flips.item()==0
    assert json.loads((ROOT/"hyperparameters.json").read_bytes())["replay022"] is False
    b = m[m.study=="transfer"]
    folds = pd.read_csv(ROOT/"folds.csv")
    locked = pd.read_csv(ROOT.parent/"kaggle-069/folds.csv").query("mode=='base'")
    key = ["seed","fold","route","threshold"]
    assert len(folds)==len(folds.merge(locked[key],validate="many_to_one"))==400
    agg = ["seed","level","route"]
    pd.testing.assert_frame_equal(folds.groupby(agg)[COUNTS].sum(),b.set_index(agg)[COUNTS].sort_index())
    assert b[b.route!="B3"].n.eq(10889).all()
    assert b[b.route=="B3"].n.eq(10787).all()
    assert folds.groupby(["seed","fold","route"]).n.nunique().eq(1).all()
    assert len(pd.read_csv(ROOT/"splits.csv"))==100
