from pathlib import Path
import json

import numpy as np
import pandas as pd
import pytest

from phisingml.datasets.html_071 import isolate71
from phisingml.training.html_scale_071 import sizes71
from phisingml.training.stage_071 import build


def test_drop_transitive_template_and_missing_groups():
    frame = pd.DataFrame({"order":range(11),"group":[1,1,2,2,3,4,4,5,6,7,8]})
    ix = np.array([0,1,2,3,4,5,7,8,9,10])
    ids = np.array(["banned","a","a","b","b","c","c","","",""])
    keep,groups,overlap,partial = isolate71(frame,ix,ids,["banned"])
    assert ix[keep].tolist()==[8,9,10]
    assert len(set(groups[keep]))==3
    assert overlap.sum()==5 and partial.sum()==2


def test_keep_whole_groups_in_fixed_order():
    frame = pd.DataFrame({"order":range(5),"group":[1,2,3,4,5]})
    ix = np.arange(5)
    ids = np.array(["a","b","a","b",""])
    keep,g,_,_ = isolate71(frame,ix,ids,["unseen"])
    assert keep.tolist()==[0,2,1,3,4]
    assert sizes71(g[keep])=={5:"full"}
    assert sizes71(np.repeat(np.arange(20000),3))=={10002:"10000",30000:"30000",50001:"50000",60000:"full"}
    with pytest.raises(AssertionError):
        sizes71(g)


def test_stage(tmp_path):
    ref = json.loads(Path("reports/scale-011.json").read_bytes())
    manifest = tmp_path/"fixture.json"
    manifest.write_text(json.dumps({k:ref[k] for k in ("revision","extractor")}))
    out = tmp_path/"job"
    build(out,manifest)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    code = (out/meta["code_file"]).read_text()
    assert "hold011" not in code and "def decisions(" not in code
    assert "CatBoostClassifier(**CB).fit(x[:n],y[:n])" in code
    assert "assert len(np.unique(merged))==8321" in code


def test_pilot_evidence(tmp_path):
    import hashlib
    from phisingml.training.stage_pilot_071 import build as pilot
    root = Path("reports/kaggle-071/pilot")
    hashes = json.loads((root/"sha256.json").read_bytes())
    for name, wanted in hashes["files"].items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==wanted
    pilot(tmp_path/"job")
    source = (tmp_path/"job/pilot.py").read_text().replace("\n","\r\n")
    assert hashlib.sha256(source.encode()).hexdigest()==hashes["script"]
    assert (root/"splits.csv").read_bytes()==Path("reports/kaggle-070/splits.csv").read_bytes()
    hist = pd.read_csv(root/"history.csv")
    assert len(hist)==75 and hist.cb_iter.eq(180).all()
    for _,block in hist.groupby(["seed","fold"]):
        assert block.sort_values("level").groups.tolist()==[1248,2496,4992]


def test_pilot_controls():
    root = Path("reports/kaggle-071/pilot")
    folds = pd.read_csv(root/"folds.csv")
    old = pd.read_csv("reports/kaggle-070/folds.csv")
    cols = "seed fold route threshold tp tn fp fn".split()
    def anchor(frame):
        return frame[cols].sort_values(cols[:3]).reset_index(drop=True)
    control = old.query("(level=='full' and route!='B3') or (level=='pilot' and route=='B3')")
    pd.testing.assert_frame_equal(anchor(control),anchor(folds.query("level=='pilot'")),check_exact=True)
    metrics = pd.read_csv(root/"metrics.csv").query("subset=='all'")
    assert len(folds)==250 and len(metrics)==50
    for _,block in metrics.groupby(["seed","route"]):
        base = block.query("level=='pilot'").iloc[0]
        assert (block.tp==base.tp+block.rescued-block.lost).all()
        assert (block.fp==base.fp+block.added-block.fixed).all()


def test_expansion_evidence(tmp_path):
    import hashlib
    from phisingml.datasets.scale_extract import NEW
    root = Path("reports/kaggle-071")
    manifest = json.loads((root/"html071.json").read_bytes())
    assert tuple(manifest["shards"])==NEW
    assert manifest["available"]-manifest["template_excluded"]-manifest["incomplete"]==manifest["eligible"]
    build(tmp_path/"job")
    hashes = json.loads((root/"sha256.json").read_bytes())
    source = (tmp_path/"job/html_scale.py").read_text().replace("\n","\r\n")
    assert hashlib.sha256(source.encode()).hexdigest()==hashes["script"]
    for name,wanted in hashes["files"].items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==wanted
    assert (root/"splits.csv").read_bytes()==(root/"pilot/splits.csv").read_bytes()
    fits = pd.read_csv(root/"fits.csv")
    assert fits.level.tolist()==["10000","30000","50000","full"]
    assert fits.train.is_monotonic_increasing and fits.cb_iter.eq(180).all()
    assert fits.iloc[-1].train==manifest["eligible"] and fits.iloc[-1].positive==manifest["positive"]
    assert fits.iloc[-1].groups==manifest["groups"]


def test_expansion_against_pilot():
    root = Path("reports/kaggle-071")
    folds = pd.read_csv(root/"folds.csv")
    prior = pd.read_csv(root/"pilot/folds.csv")
    def anchor(f):
        return f.query("level=='pilot'").reset_index(drop=True)
    pd.testing.assert_frame_equal(anchor(folds),anchor(prior),check_exact=True)
    assert folds.groupby(["route","seed","fold"]).threshold.nunique().eq(1).all()
    metrics = pd.read_csv(root/"metrics.csv").query("subset=='all'")
    assert len(folds)==400 and len(metrics)==80
    for _,block in metrics.groupby(["seed","route"]):
        base = block.query("level=='pilot'").iloc[0]
        assert (block.tp==base.tp+block.rescued-block.lost).all()
        assert (block.fp==base.fp+block.added-block.fixed).all()
