import builtins
import csv
import json
from pathlib import Path
import runpy
import symtable

import numpy as np
import pytest

from phisingml.training.stage_029 import build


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


def test_bins(job):
    assert job["gap_bin"](np.array([-.1,0,.05,.15,.30,.31])).tolist()==["flag","flag","near","mid","far","deep"]


def test_diagnosis(job):
    a = np.ones((5,28))
    g = np.array([1,1,2,3,4])
    gaps = np.array([[.1,.2,0,.1,-.1],[.1,.2,.2,-.1,.1]])
    df = job["summarize"](a,np.array([1,1,1,0,0]),g,np.arange(5),gaps,np.arange(5),np.ones(5))
    row = df.iloc[0]
    assert row.joint==2 and row.joint_groups==1 and row.fnAVG==3
    assert row.fp022==row.fpAVG==1
    assert set(job["REFERENCE"])=={"splits","metrics","changes"}


def test_reproduction(job):
    folder = Path("reports/kaggle-029")
    for name,raw in job["REFERENCE"].items():
        with (folder/(name+".csv")).open() as f:
            actual = list(csv.DictReader(f))
        expected = list(csv.DictReader(raw.splitlines()))
        assert len(actual)==len(expected)
        for a,b in zip(actual,expected):
            for key in a:
                if a[key]!=b[key]:
                    assert float(a[key])==pytest.approx(float(b[key]),abs=1e-10)
    cfg = json.loads((folder/"hyperparameters.json").read_bytes())
    assert cfg["run"]=="029" and cfg["b3"]==job["CFG"]["b3"]


def test_partition_totals():
    with Path("reports/kaggle-029/diagnosis.csv").open() as f:
        rows = list(csv.DictReader(f))
    axes = {r["axis"] for r in rows}
    assert len(axes)==12
    counts = "positive negative joint fn022 fnAVG fp022 fpAVG tn022 tnAVG".split()
    for axis in axes:
        subset = [r for r in rows if r["axis"]==axis]
        for folds in ({"all"},set("01234")):
            part = [r for r in subset if r["fold"] in folds]
            assert [sum(int(r[k]) for r in part) for k in counts]==[22707,67120,2995,3224,3208,1272,1240,65848,65880]
    assert not any(int(r["joint"]) for r in rows if r["level"]=="flag")
