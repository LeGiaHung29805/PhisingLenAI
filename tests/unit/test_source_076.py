import ast
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.training.source_076 import cells, decompose, measure
from phisingml.training.stage_076 import build


def test_shifts_and_support():
    a = np.array([[100,10],[300,90],[1,0]])
    b = np.array([[300,30],[100,30],[50,5]])
    r = decompose(a,b)
    assert r["shared"]==2 and r["within"]==0
    assert np.isclose(r["mix"],-.10) and np.isclose(r["right_coverage"],400/450)
    c = decompose(a,np.array([[100,20],[300,120],[0,0]]))
    assert c["mix"]==0 and np.isclose(c["within"],.1)
    assert "delta" not in decompose(a,b,minimum=301)


def test_structure_and_margins():
    a = np.zeros((4,28))
    a[:,3] = [1,2,1,2]
    a[:,21] = [0,0,1,1]
    a[3,[4,6]] = 1
    core,fine = cells(a)
    assert core.tolist()==[0,1,2,3] and fine.tolist()==[0,4,8,15]
    d = measure(np.array([0,0,0,1]),np.array([1,1,2,3]),np.array([0,.1,-.1,.2]))
    assert (d["fp"],d["tp"],d["far"],d["group_fpr"])==(2,1,0,.5)


def test_frozen_job(tmp_path):
    build(tmp_path)
    meta = json.loads((tmp_path/"kernel-metadata.json").read_bytes())
    assert not meta["enable_internet"] and meta["is_private"]
    assert not any("comp" in name for name in meta["dataset_sources"]+meta["kernel_sources"])
    code = (tmp_path/"source.py").read_bytes()
    assert not any(isinstance(t,ast.Attribute) and t.attr.startswith("fit") for t in ast.walk(ast.parse(code)))
    pins = json.loads(Path("reports/kaggle-076/sha256.json").read_bytes())
    assert hashlib.sha256(code).hexdigest()==pins["script_lf"]
    for name,sha in pins["files"].items():
        assert hashlib.sha256((Path("reports/kaggle-076")/name).read_bytes()).hexdigest()==sha


def test_results_and_pairing():
    def load(name):
        return pd.read_csv(Path("reports/kaggle-076")/(name+".csv"))
    df = load("metrics")
    assert (df.n==df.tp+df.fp+df.tn+df.fn).all()
    np.testing.assert_allclose(df.fpr,df.fp/(df.fp+df.tn))
    np.testing.assert_allclose(df.recall,df.tp/(df.tp+df.fn))
    assert df[df.route=="B1_022"].fp.tolist()==[60,2152]
    r = load("replay")
    assert len(r)==100
    old = pd.read_csv("reports/kaggle-073/folds.csv").query("level=='pilot' and route!='W25'")
    ext = pd.read_csv("reports/kaggle-073/content_folds.csv").query("arm=='combined' and route=='W50'").assign(route="W073")
    keys = ["seed","fold","route"]
    for data in (r,pd.concat([old,ext])):
        assert not data.duplicated(keys).any()
    for col in ["tp","fp","tn","fn","threshold"]:
        np.testing.assert_allclose(r.set_index(keys)[col].sort_index(),pd.concat([old,ext]).set_index(keys)[col].sort_index())
    fp = df.query("source=='all'").pivot(index="seed",columns="route",values="fp")
    pairs = load("paired").query("label==0").set_index("seed")
    assert (fp.W50==pairs[["both","b1_only","b3_only","neither"]].sum(axis=1)).all()
    assert (fp.W073-fp.W50==pairs.added073-pairs.removed073).all()
    for route,rows in load("repeat").groupby("route"):
        assert rows.neg.sum()==6517 and rows.neg@rows.votes==fp[route].sum()
    effects = load("effects")
    np.testing.assert_allclose(effects.delta,effects.mix+effects.within,atol=1e-12)
