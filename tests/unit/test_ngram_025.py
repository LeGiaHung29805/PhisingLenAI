import builtins
import csv
import json
from pathlib import Path
import runpy
import symtable

import numpy as np
import pytest

from phisingml.training.stage_025 import build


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


def test_stage(job):
    assert job["widths"]("LS")== (36,28)
    assert job["widths"]("LT")== (28,36)
    assert job["LEXICAL_SHA"]==json.loads(Path("reports/kaggle-024/hyperparameters.json").read_bytes())["features_sha"]


FOLDER = Path("reports/kaggle-025")


def config():
    return json.loads((FOLDER/"hyperparameters.json").read_bytes())


def rows(name):
    with (FOLDER/(name+".csv")).open() as f:
        return list(csv.DictReader(f))


def test_025_locked_selection():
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
        (t,b) for t in ("021","022","LS","LT") for b in (55,61)}
    for r in budgets:
        assert int(r["fp"])<=int(r["budget"])
        assert int(r["tp"])+int(r["fn"])==910
        assert int(r["fp"])+int(r["tn"])==3090
    best = min((r for r in budgets if r["budget"]=="61" and r["trial"] in ("LS","LT")),
               key=lambda r:(-int(r["tp"]),int(r["fp"]),float(r["brier"]),r["trial"]))
    assert cfg["selected"]==best["trial"]
    assert float(best["threshold"])==pytest.approx(cfg["thresholds"]["b1"])
    assert len(rows("history"))==18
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




def test_comparison(job):
    cfg = config()
    assert cfg["features_sha"]==job["FEATURE_SHA"]
    assert cfg["lexical_sha"]==job["LEXICAL_SHA"]
    records = rows("folds")
    assert len(records)==48
    for name,trial in (("svm","LS"),("trees","LT")):
        params = cfg["trials"][trial]
        assert (params["svm_width"],params["tree_width"])==job["widths"](trial)
        assert params["unchanged_max_error"]<=1e-10
        data = {(int(r["fold"]),int(r["width"]),r["host"]):r for r in records if r["component"]==name}
        for width in (28,36):
            assert sum(int(data[f,width,"all"]["n"]) for f in range(3))==89827
            assert sum(int(data[f,width,"all"]["groups"]) for f in range(3))==cfg["lock"]["summary"]["train"]["groups"]
            for f in range(3):
                all_hosts = data[f,width,"all"]
                assert 1000*int(all_hosts["fp"])<=18*(int(all_hosts["fp"])+int(all_hosts["tn"]))
                for k in ("n","fp","tp","tn","fn","rescued","lost"):
                    assert int(all_hosts[k])==sum(int(data[f,width,h][k]) for h in ("small","medium","large"))
                for h in ("all","small","medium","large"):
                    row = data[f,width,h]
                    assert int(row["tp"])==int(data[f,28,h]["tp"])+int(row["rescued"])-int(row["lost"])


@pytest.mark.parametrize("trial",["LS","LT"])
def test_route(job,trial):
    from types import SimpleNamespace
    from phisingml.training.b1_020 import encode,policy_sha,POLICY
    from phisingml.training.b1_025 import predict_b1
    x,a = encode(["https://example.org","https://example.org/"])
    sw,tw = job["widths"](trial)
    scaler = SimpleNamespace(n_features_in_=sw,transform=lambda a:a)
    trees = SimpleNamespace(n_features_in_=tw,predict_proba=lambda a:np.column_stack([a[:,0],a[:,-1]]))
    svm = SimpleNamespace(decision_function=lambda x:x.toarray()[:,-1])
    tf = SimpleNamespace(transform=lambda x:x)
    b1 = (np.array([0]),tf,scaler,svm,trees)
    features = job["extend"](x,a,"L")
    scores = job["margins"](b1,x,features)
    altered = features.copy()
    altered[:,35] += .1
    delta = job["margins"](b1,x,altered)-scores
    assert (delta[:,int(trial=="LT")]!=0).all()
    assert (delta[:,int(trial=="LS")]==0).all()
    bundle = dict(b1=b1,trial=trial,policy=POLICY,policy_sha=policy_sha(),extractor=job["AUDIT"]["extractor"],
                  features_sha=job["FEATURE_SHA"],lexical_sha=job["LEXICAL_SHA"],thresholds=dict(b1=.5),
                  logistic=SimpleNamespace(predict_proba=lambda z:z))
    pred,_ = predict_b1(bundle,["https://example.org","https://example.org/"])
    np.testing.assert_allclose(pred,scores[:,1])
    assert pred[0]==pred[1]
    with pytest.raises(ValueError):
        predict_b1(dict(bundle,lexical_sha="invalid"),["https://example.org"])
