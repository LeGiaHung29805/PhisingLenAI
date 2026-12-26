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

def test_external_evidence(tmp_path):
    root = Path("reports/kaggle-075b")
    pins = json.loads((root/"sha256.json").read_bytes())
    for name,sha in pins["files"].items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==sha
    for func,name,key in [(build,"infer.py","script"),(replay,"freeze.py","replay")]:
        out = tmp_path/key
        func(out)
        code = (out/name).read_text()
        assert hashlib.sha256(code.replace("\n","\r\n").encode()).hexdigest()==pins[key]
        if key=="script":
            assert not any(isinstance(n,ast.Attribute) and n.attr.startswith("fit") for n in ast.walk(ast.parse(code)))
    info = json.loads((root/"comp075.json").read_bytes())
    assert sum(info[k] for k in ["union","linked","duplicates"])+info["all"]["n"]==15358
    df = pd.read_csv(root/"decisions075.csv")
    assert len(df)==104
    summary = pd.read_csv(root/"summary075.csv").set_index(["subset","route"])
    for (subset,route),s in df.groupby(["subset","route"]):
        data = info["full" if subset=="html" else "all"]
        assert (s.tp+s.fn==data["positive"]).all() and (s.tn+s.fp==data["n"]-data["positive"]).all()
        np.testing.assert_allclose(s.recall,s.tp/(s.tp+s.fn))
        np.testing.assert_allclose(s.fpr,s.fp/(s.fp+s.tn))
        assert len(s)==(25 if route.startswith("W50") else 1)
        for col in ["tp","fp","tn","fn","recall","fpr","f1","precision","macro_f1","roc_auc","ap"]:
            assert np.isclose(summary.loc[(subset,route),col],s[col].mean())
    paired = df[df.route.str.startswith("W50")].pivot(index=["subset","seed","fold"],columns="route",values="threshold")
    assert len(paired)==50 and paired.W50.equals(paired.W50_073)
