import builtins
import csv
import json
from pathlib import Path
import runpy
import symtable

import numpy as np
import pytest

from phisingml.training.stage_028 import build


@pytest.fixture
def job(tmp_path):
    folder = tmp_path/"job"
    build(folder)
    meta = json.loads((folder/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    assert all("confirm" not in name for name in meta["dataset_sources"])
    tree = symtable.symtable((folder/"train.py").read_text(),"train.py","exec")
    known = set(tree.get_identifiers()) | set(dir(builtins))
    assert not {s.get_name() for f in tree.get_children() for s in f.get_symbols()
                if s.is_global() and s.get_name() not in known}
    return runpy.run_path(str(folder/"train.py"))


def test_isolation(job):
    g = np.repeat(np.arange(120),2)
    pool = np.arange(200)
    blocks = job["partition"](pool,g,0)
    assert [len(ix) for ix in blocks]==[180,10,10]
    assert np.array_equal(np.sort(np.concatenate(blocks)),pool)
    assert sum(len(set(g[ix])) for ix in blocks)==100
    for x,y in zip(blocks,job["partition"](pool,g,0)):
        np.testing.assert_array_equal(x,y)
    assert not np.array_equal(blocks[1],job["partition"](pool,g,1)[1])


def test_budgets(job):
    assert job["budgets"](3090)==dict(primary=61,guard=55)
    assert job["budgets"](1000)==dict(primary=19,guard=18)
    for n in range(1,4000):
        b = job["budgets"](n)["primary"]
        assert b*50<n<=(b+1)*50
    y = np.r_[np.ones(10),np.zeros(100)]
    p = y.astype(bool)
    p[0] = False
    p[-1] = True
    assert job["measure"](y,p)["passed"]
    p[-2] = True
    assert not job["measure"](y,p)["passed"]


def test_paired(job):
    y = np.tile([1,0],50)
    g = np.repeat(np.arange(50),2)
    v = np.array([~y.astype(bool),y.astype(bool)])
    ci = job["paired_ci"](y,g,v,30)
    assert ci["delta_recall"]==[1,1] and ci["delta_fpr"]==[-1,-1]
    assert job["changes"](y,v)==dict(rescued=50,lost=0,added_fp=0,removed_fp=50)

FOLDER = Path("reports/kaggle-028")


def rows(name):
    with (FOLDER/(name+".csv")).open() as f:
        return list(csv.DictReader(f))


def test_replay_and_coverage(job):
    cfg = json.loads((FOLDER/"hyperparameters.json").read_bytes())
    assert cfg["lock"]==job["CFG"]["lock"]
    assert cfg["baseline_sha"]==job["CFG"]["bundle_sha256"]
    assert cfg["avg_sha"]==job["AVG"]["bundle_sha256"]
    assert cfg["second_sha"]==job["SECOND"]["bundle_sha256"]
    assert cfg["b3"]==job["CFG"]["b3"]
    replay = {(r["source"],r["model"]):(int(r["tp"]),int(r["fp"])) for r in rows("replay")}
    assert replay=={("validation","022"):(802,60),("validation","AVG"):(810,61),
                    ("pilot","022"):(498,15),("pilot","AVG"):(496,16),("pilot","B3"):(501,12)}
    splits = rows("splits")
    assert len({r["sha256"] for r in splits})==len(splits)==20
    for subset in [[r for r in splits if r["fold"]==str(f)] for f in range(5)]+[
            [r for r in splits if r["part"]=="held"]]:
        assert sum(int(r["n"]) for r in subset)==89827
        assert sum(int(r["positive"]) for r in subset)==22707
        assert sum(int(r["groups"]) for r in subset)==72208


def test_out_of_fold(job):
    results = rows("metrics")
    history = rows("history")
    assert len(results)==24 and len(history)==60
    for r in history:
        assert int(r["trees"])==400 and int(r["logistic_iter"])>0
        if r["part"]=="threshold":
            assert int(r["fp"])<=int(r["budget"])
            assert int(r["budget"])==job["budgets"](int(r["tn"])+int(r["fp"]))[r["limit"]]
    for limit in job["LIMITS"]:
        subset = {(r["fold"],r["model"]):r for r in results if r["limit"]==limit}
        for method in job["METHODS"]:
            pooled = subset["all",method]
            for key in ("tp","fp","tn","fn"):
                assert int(pooled[key])==sum(int(subset[str(f),method][key]) for f in range(5))
            assert int(pooled["tp"])+int(pooled["fn"])==22707
            assert int(pooled["fp"])+int(pooled["tn"])==67120
            for f in range(5):
                r = subset[str(f),method]
                same = [h for h in history if (h["model"],h["fold"],h["limit"])==(method,str(f),limit)]
                assert len(same)==3 and all(h["threshold"]==r["threshold"] for h in same)
        for row in rows("changes"):
            if row["limit"]!=limit:
                continue
            a,b = (subset[row["fold"],m] for m in job["METHODS"])
            assert int(b["tp"])-int(a["tp"])==int(row["rescued"])-int(row["lost"])
            assert int(b["fp"])-int(a["fp"])==int(row["added_fp"])-int(row["removed_fp"])


def test_thresholds_locked_before_scoring():
    log = json.loads((FOLDER/"kaggle-log.json").read_bytes())
    for fold in range(5):
        locks = [r["time"] for r in log if r["data"].startswith(f"LOCK {fold} ")]
        scores = [r["time"] for r in log if r["data"].startswith(f"HELD {fold} ")]
        assert len(locks)==2 and len(scores)==4 and max(locks)<min(scores)
