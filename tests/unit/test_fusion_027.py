import builtins
import csv
import json
from pathlib import Path
import runpy
import symtable

import numpy as np
import pytest

from phisingml.training.stage_027 import build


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


def test_combine(job):
    z = np.array([[2.,-2.,.4],[-1.,1.,.7]])
    for trial,first in [("AVG",[0,0]),("MIX",[1,-.5])]:
        x = job["combine"](trial,z)
        np.testing.assert_allclose(x[:,0],first)
        np.testing.assert_allclose(x[:,1],z[:,2])
    np.testing.assert_equal(job["combine"]("TRI",z),z)
    np.testing.assert_equal(job["combine"]("GAP",z)[:,3],[4,2])
    with pytest.raises(ValueError):
        job["combine"]("AVG",z[:,:2])


def test_disagreement(job):
    z = np.array([[int(bit) for bit in format(i,"03b")] for i in range(8)]+[[0,0,0]])
    rows = job["disagreement"](0,z,np.array([1]*8+[0]),np.arange(9))
    assert [r["pattern"] for r in rows]==[format(i,"03b") for i in range(8)]
    assert [r["positive"] for r in rows]==[1]*8
    assert [r["negative"] for r in rows]==[1]+[0]*7


FOLDER = Path("reports/kaggle-027")


def config():
    return json.loads((FOLDER/"hyperparameters.json").read_bytes())


def rows(name):
    with (FOLDER/(name+".csv")).open() as f:
        return list(csv.DictReader(f))


def test_027_locked_selection():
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
        (t,b) for t in ("021","022","AVG","MIX","TRI","GAP") for b in (55,61)}
    for r in budgets:
        assert int(r["fp"])<=int(r["budget"])
        assert int(r["tp"])+int(r["fn"])==910
        assert int(r["fp"])+int(r["tn"])==3090
    best = min((r for r in budgets if r["budget"]=="61" and r["trial"] in ("AVG","MIX","TRI","GAP")),
               key=lambda r:(-int(r["tp"]),int(r["fp"]),float(r["brier"]),r["trial"]))
    assert cfg["selected"]==best["trial"]
    assert float(best["threshold"])==pytest.approx(cfg["thresholds"]["b1"])
    assert len(rows("history"))==12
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




def test_disagreement_evidence(job):
    cfg = config()
    assert cfg["features_sha"]==job["FEATURE_SHA"]
    assert cfg["channel_sha"]==job["SECOND"]["features_sha"]
    assert cfg["second_sha"]==job["SECOND"]["bundle_sha256"]
    assert (cfg["replay026"]["tp"],cfg["replay026"]["fp"])==(800,61)
    assert {k:v["width"] for k,v in cfg["trials"].items()}==dict(AVG=2,MIX=2,TRI=3,GAP=4)
    data = rows("folds")
    assert len(data)==24 and sum(int(r["n"]) for r in data)==89827
    assert sum(int(r["positive"]) for r in data)==22707
    for f in range(3):
        fold = [r for r in data if int(r["fold"])==f]
        assert {r["pattern"] for r in fold}=={format(i,"03b") for i in range(8)}
        n = sum(int(r["negative"]) for r in fold)
        for i in range(3):
            assert sum(int(r["negative"]) for r in fold if r["pattern"][i]=="1")<=n*18//1000
    for key,value in [("000",2436),("010",326),("100",397)]:
        assert sum(int(r["positive"]) for r in data if r["pattern"]==key)==value


def test_prediction(job):
    from types import SimpleNamespace
    from phisingml.training.b1_020 import encode,policy_sha,POLICY
    from phisingml.training.b1_026 import channels
    from phisingml.training.b1_027 import predict_b1
    urls = ["https://example.org","https://example.org/","https://example.org/abc"]
    x,a = encode(urls)
    hp = channels(urls)
    scaler = SimpleNamespace(transform=lambda a:a)
    tree = SimpleNamespace(predict_proba=lambda a:np.column_stack([a[:,0],a[:,1]]))
    svm = SimpleNamespace(decision_function=lambda x:np.asarray(x.sum(axis=1)).ravel())
    tf = SimpleNamespace(transform=lambda x:x)
    def model(text):
        return (np.asarray(text.sum(axis=0)).ravel()>0,tf,scaler,svm,tree)
    models = (model(x),model(hp)+("P",))
    for trial in job["TRIALS"]:
        bundle = dict(b1=models,trial=trial,policy=POLICY,policy_sha=policy_sha(),extractor=job["AUDIT"]["extractor"],
                      features_sha=job["FEATURE_SHA"],channel_sha=job["SECOND"]["features_sha"],thresholds=dict(b1=.5),
                      logistic=SimpleNamespace(predict_proba=lambda z:np.column_stack([z[:,0],z.sum(axis=1)])))
        p,_ = predict_b1(bundle,urls)
        np.testing.assert_allclose(p,job["fusion_parts"](bundle,(x,hp),a)["combined"])
        assert p[0]==p[1]
        with pytest.raises(ValueError):
            predict_b1(dict(bundle,channel_sha="invalid"),urls)
