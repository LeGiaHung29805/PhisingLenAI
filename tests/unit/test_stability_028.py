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
