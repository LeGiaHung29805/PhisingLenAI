import builtins
import csv
import json
from pathlib import Path
import runpy
import symtable

import numpy as np
import pytest

from phisingml.training.stage_031 import build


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


def test_masks(job):
    from phisingml.training.b1_020 import encode
    from phisingml.training.b1_026 import channels
    urls = ["https://example.org","http://example.org/ab","https://example.org/a/b?x=1"]
    _,a = encode(urls)
    assert job["proxies"](a,channels(urls))["length_from_path_counts"]==3
    for name,cols in job["DROP"].items():
        out = job["ablate"](a,name)
        assert np.array_equal(np.flatnonzero((out!=a).any(axis=0)),cols)
        assert not np.shares_memory(a,out)
    groups = job["groups_for"](a)
    assert groups["root"].sum()==1 and groups["https_other"].sum()==1
    assert not (groups["http_all"]&groups["https_all"]).any()


FOLDER = Path("reports/kaggle-031")


def rows(name):
    with (FOLDER/(name+".csv")).open() as f:
        return list(csv.DictReader(f))


def test_controls(job):
    cfg = json.loads((FOLDER/"hyperparameters.json").read_bytes())
    assert cfg["b3"]==job["CFG"]["b3"] and cfg["run"]=="031"
    assert cfg["baseline_sha"]==job["CFG"]["bundle_sha256"]
    assert len(cfg["weights"])==5 and cfg["proxies"]["n"]==89827
    assert set(cfg["variants"])==set(job["DROP"])
    for variant in job["DROP"]:
        assert rows(variant+"_splits")==list(csv.DictReader(job["REFERENCE"]["splits"].splitlines()))
        history = rows(variant+"_history")
        assert len(history)==60
        for r in history:
            if r["part"]=="threshold":
                assert int(r["fp"])<=int(r["budget"])
    for r,e in zip(rows("FULL_metrics"),csv.DictReader(job["REFERENCE"]["metrics"].splitlines()),strict=True):
        for key in ("tp","fn","fp","tn"):
            assert r[key]==e[key]


def test_slices(job):
    data = rows("slices")
    assert len(data)==4*5*2*30
    for model in ("022","AVG"):
        for variant in job["DROP"]:
            metrics = rows(variant+"_metrics")
            for fold in map(str,range(5)):
                part = {r["group"]:r for r in data if r["model"]==model and r["fold"]==fold and r["variant"]==variant}
                baseline, = [r for r in data if r["model"]==model and r["fold"]==fold and r["variant"]=="FULL" and r["group"]=="all"]
                record, = [r for r in metrics if r["model"]==model and r["fold"]==fold and r["limit"]=="primary"]
                for key,plus,minus in [("tp","rescued","lost"),("fp","added_fp","removed_fp")]:
                    assert record[key]==part["all"][key]
                    assert int(record[key])==int(baseline[key])+int(part["all"][plus])-int(part["all"][minus])
                for key in ("positive","negative","tp","fp","rescued","lost","added_fp","removed_fp"):
                    assert int(part["all"][key])==sum(int(part[k][key]) for k in ("root","short","medium","long"))
                    for name in ("all","other","root","short","medium","long","query","no_query","subdomain","no_subdomain"):
                        assert int(part[name][key])==sum(int(part[p+name][key]) for p in ("https_","http_"))
