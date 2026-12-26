from pathlib import Path
import ast
import json
import hashlib

import numpy as np
import pandas as pd

from phisingml.datasets.comp_075b import isolate
from phisingml.training.infer_075b import measures,interval
from phisingml.training.replay_075b import build as replay
from phisingml.training.stage_075b import build


def test_remove_connected_components_and_conflicts():
    rows = pd.DataFrame(dict(serial=range(10),label=[0,0,1,0,1,0,0,1,1,0],domain=list("abbcdefghi"),
        url_hash=list("ABCXXFFHIJ"),content_hash=list("01a3456bb9"),cluster=list("xx23456789"),
        snapshot_id=[""]*10,decode_error=[False]*10))
    refs = dict.fromkeys(["phresh","vn","external","url","hash","cluster","dom"],set())
    refs["phresh"] = {"a"}
    keep,counts = isolate(rows,refs)
    assert keep.serial.tolist()==[5,7,9]
    assert counts["direct"]["conflict"]==2 and counts["linked"]==2
    assert counts["duplicates"]==2


def test_scores_and_group_bootstrap():
    y = np.array([1,1,0,0])
    p = np.array([.9,.6,.7,.1])
    d = p>=.65
    m = measures(y,p,d)
    assert m["recall"]==m["fpr"]==m["precision"]==m["f1"]==.5 and m["roc_auc"]==.75
    result = interval(y,np.array([1,2,1,2]),d)
    assert result["groups"]==2 and result["draws"]==2000


def test_stage_replay_without_comp(tmp_path):
    out = tmp_path/"replay"
    replay(out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert not any("comp-075" in s for s in meta["dataset_sources"])
    code = (out/"freeze.py").read_text()
    assert "assert len(frozen)==50" in code and "REPLAY.items()" in code
