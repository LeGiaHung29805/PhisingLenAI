import builtins
import csv
import json
from pathlib import Path
import runpy
import symtable

import numpy as np
import pytest

from phisingml.training.stage_030 import build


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


def test_pairs(job):
    from phisingml.datasets.protocol_030 import pairs
    from phisingml.training.b1_020 import encode
    urls = ["http://example.org:8080/abc?test=1","https://example.org:8080/abc?test=1"]
    _,a = encode(urls)
    _,alt = pairs(urls)
    np.testing.assert_equal(alt,a[::-1][:,[0,15,17,21]])
    mask = job["transformed"](a,a[::-1],"MASK")
    assert mask[:,21].sum()==0 and mask[0,0]!=mask[1,0]
    neutral = job["transformed"](a,a[::-1],"NEUTRAL")
    np.testing.assert_equal(neutral[0],neutral[1])
    assert len(set(job["NAMES"]))==28 and job["NAMES"][21]=="https"


FOLDER = Path("reports/kaggle-030")


def rows(name):
    with (FOLDER/(name+".csv")).open() as f:
        return list(csv.DictReader(f))


def test_controls(job):
    cfg = json.loads((FOLDER/"hyperparameters.json").read_bytes())
    assert cfg["protocol"]==job["PROTOCOL"] and cfg["b3"]==job["CFG"]["b3"]
    for variant in ("FULL","MASK","NEUTRAL"):
        assert rows(variant+"_splits")==list(csv.DictReader(job["REFERENCE"]["splits"].splitlines()))
        metrics = rows(variant+"_metrics")
        for model in ("022","AVG"):
            total, = [r for r in metrics if r["model"]==model and r["limit"]=="primary" and r["fold"]=="all"]
            sample = [r for r in rows("slices") if r["variant"]==variant and r["model"]==model and r["group"]=="all"]
            assert len(sample)==5
            for key in ("tp","fp"):
                assert sum(int(r[key]) for r in sample)==int(total[key])
            assert sum(int(r["joint"]) for r in sample)==2995
    baseline = rows("FULL_metrics")
    for r,e in zip(baseline,csv.DictReader(job["REFERENCE"]["metrics"].splitlines()),strict=True):
        for key in ("tp","fn","fp","tn"):
            assert r[key]==e[key]


def test_protocol_invariance(job):
    data = rows("pairs")
    assert len(data)==120
    for r in data:
        if r["variant"]=="NEUTRAL" or (r["variant"]=="MASK" and r["intervention"]=="flag"):
            assert all(int(r[k])==0 for k in ("rescued","lost","added_fp","removed_fp","joint_flips"))
    data = rows("sensitivity")
    assert len(data)==5*28*2*3
    for model in ("022","AVG"):
        for name in job["NAMES"]:
            records = [r for r in data if r["feature"]==name and r["model"]==model]
            assert sum(int(r["n"]) for r in records if r["group"]=="all")==89827
            for key in ("n","rescued","lost","added_fp","removed_fp","loss_sum"):
                assert sum(float(r[key]) for r in records if r["group"]=="all")==pytest.approx(
                    sum(float(r[key]) for r in records if r["group"]!="all"))
