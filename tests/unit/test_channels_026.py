import builtins
import csv
import json
from pathlib import Path
import runpy
import symtable

import numpy as np
import pytest

from phisingml.training.stage_026 import build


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


def test_channels(job):
    from phisingml.training.b1_026 import channels
    from phisingml.training.b1_020 import encode
    urls = ["https://example.org","https://example.org/","https://example.org/foo",
            "https://example.net/foo","https://example.net/foo?a=1"]
    x = channels(urls)
    assert x.shape==(5,2**21)
    assert (x[0]!=x[1]).nnz==0 and (x[3]!=x[4]).nnz==0
    assert (x[0,:2**20]!=x[2,:2**20]).nnz==0 and x[0,2**20:].nnz==0
    assert (x[2,2**20:]!=x[3,2**20:]).nnz==0
    assert (x[2,:2**20]!=x[3,:2**20]).nnz>0
    old,a = encode(urls)
    keys = np.asarray(list(job["fingerprints"](old,a)),dtype="S64")
    unique,ix = np.unique(keys,return_index=True)
    assert (job["remap"]((unique,x[ix]),old,a)!=x).nnz==0
    with pytest.raises(AssertionError):
        job["remap"]((unique[1:],x[ix[1:]]),old,a)


def test_ratios(job):
    from scipy.sparse import csr_matrix
    keep = np.zeros(2**21,bool)
    keep[[1,-1]] = True
    x = csr_matrix([[.6,.8]])
    for trial,ratio in [("HP",.75),("H",1.5),("P",.375)]:
        v = job["weighted"](x,keep,trial).toarray()[0]
        assert np.linalg.norm(v)==pytest.approx(1.)
        assert v[0]/v[1]==pytest.approx(ratio)


FOLDER = Path("reports/kaggle-026")


def config():
    return json.loads((FOLDER/"hyperparameters.json").read_bytes())


def rows(name):
    with (FOLDER/(name+".csv")).open() as f:
        return list(csv.DictReader(f))


def test_026_locked_selection():
    cfg = config()
    base = json.loads(Path("reports/kaggle-022/hyperparameters.json").read_bytes())
    for k in ("b3","svm","forest","normalization","lock","pilot_split","external_hashes"):
        assert cfg[k]==base[k]
    assert cfg["baseline_sha"]==base["bundle_sha256"]
    assert cfg["baseline_threshold"]==base["thresholds"]["b1"]
    assert cfg["thresholds"]["b3"]==base["thresholds"]["b3"]
    assert cfg["pair_count"]==10323 and cfg["pair_flips"]==0
    budgets = rows("budgets")
    assert {(r["trial"],int(r["budget"])) for r in budgets}=={
        (t,b) for t in ("021","022","HP","H","P") for b in (55,61)}
    for r in budgets:
        assert int(r["fp"])<=int(r["budget"])
        assert int(r["tp"])+int(r["fn"])==910
        assert int(r["fp"])+int(r["tn"])==3090
    best = min((r for r in budgets if r["budget"]=="61" and r["trial"] in ("HP","H","P")),
               key=lambda r:(-int(r["tp"]),int(r["fp"]),float(r["brier"]),r["trial"]))
    assert cfg["selected"]==best["trial"]
    assert float(best["threshold"])==pytest.approx(cfg["thresholds"]["b1"])
    assert len(rows("history"))==9
    delta = cfg["validation_delta"]
    assert delta["old_joint"]==97
    assert 802+delta["joint_recovered"]+delta["other_recovered"]-delta["lost"]==int(best["tp"])
    assert 60+delta["added_fp"]-delta["removed_fp"]==int(best["fp"])
    metrics = {(r["source"],r["model"]):r for r in rows("metrics")}
    assert len(metrics)==7 and not metrics["rmit","B1"]["fpr"]
    for k,n in zip(("tp","fp","tn","fn"),(501,12,920,110)):
        assert float(metrics["validation","B1"][k])==int(best[k])
        assert float(metrics["pilot","B3"][k])==n
        assert float(metrics["pilot","B3+B1"][k])==n+float(metrics["pilot","fallback"][k])
    for tag in ("validation","pilot","uci","rmit"):
        splits = [r for r in rows("strata") if r["source"]==tag and r["component"]=="combined"
                  and r["path"]!="all"]
        for k in ("tp","fp","tn","fn"):
            assert sum(float(r[k] or 0) for r in splits) == float(metrics[tag,"B1"][k] or 0)




def test_folds(job):
    cfg = config()
    assert cfg["features_sha"]==job["FEATURE_SHA"]
    assert cfg["channels"]==job["CHANNELS"]
    assert set(cfg["trials"])=={"HP","H","P"}
    assert all(t["unchanged_max_error"]<1e-10 for t in cfg["trials"].values())
    assert all(int(r["trees"])==400 for r in rows("history"))
    data = {(int(r["fold"]),r["trial"],r["host"]):r for r in rows("folds")}
    assert len(data)==48
    assert sum(int(data[f,"022","all"]["fn"]) for f in range(3))==2762
    for trial in ("022","HP","H","P"):
        assert sum(int(data[f,trial,"all"]["n"]) for f in range(3))==89827
        assert sum(int(data[f,trial,"all"]["groups"]) for f in range(3))==cfg["lock"]["summary"]["train"]["groups"]
        for f in range(3):
            total = data[f,trial,"all"]
            assert 1000*max(int(total["svm_fp"]),int(total["trees_fp"]))<=18*(int(total["fp"])+int(total["tn"]))
            for k in ("n","fp","tp","tn","fn","rescued","lost","trees_fp","svm_fp"):
                assert int(total[k])==sum(int(data[f,trial,h][k]) for h in ("small","medium","large"))
            for h in ("all","small","medium","large"):
                row = data[f,trial,h]
                orig = data[f,"022",h]
                assert row["trees_fp"]==orig["trees_fp"]
                assert int(row["tp"])==int(orig["tp"])+int(row["rescued"])-int(row["lost"])
                assert float(row["fpr"])==pytest.approx(int(row["fp"])/(int(row["fp"])+int(row["tn"])))


def test_inference(job):
    from types import SimpleNamespace
    from phisingml.training.b1_020 import encode,policy_sha,POLICY
    from phisingml.training.b1_026 import channels,predict_b1
    urls = ["https://example.org","https://example.org/","https://example.org/abc"]
    text = channels(urls)
    _,a = encode(urls)
    keep = np.asarray(text.sum(axis=0)).ravel()>0
    scaler = SimpleNamespace(transform=lambda a:a)
    trees = SimpleNamespace(predict_proba=lambda a:np.column_stack([a[:,0],a[:,1]]))
    svm = SimpleNamespace(decision_function=lambda x:np.asarray(x.sum(axis=1)).ravel())
    tf = SimpleNamespace(transform=lambda x:x)
    for trial in ("HP","H","P"):
        b1 = (keep,tf,scaler,svm,trees,trial)
        bundle = dict(b1=b1,trial=trial,policy=POLICY,policy_sha=policy_sha(),extractor=job["AUDIT"]["extractor"],
                      features_sha=job["FEATURE_SHA"],thresholds=dict(b1=.5),
                      logistic=SimpleNamespace(predict_proba=lambda z:z[:,::-1]))
        p,_ = predict_b1(bundle,urls)
        np.testing.assert_allclose(p,job["margins"](b1,text,a)[:,0])
        assert p[0]==p[1]
        with pytest.raises(ValueError):
            predict_b1(dict(bundle,features_sha="invalid"),urls)
