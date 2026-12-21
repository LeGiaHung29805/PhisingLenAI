import builtins
import csv
import json
from pathlib import Path
import runpy
import symtable

import numpy as np
import pytest

from phisingml.training.stage_023 import build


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


def test_023_negative_cut(job):
    cut = job["negative_cut"]
    scores = np.arange(1000,dtype=float)
    assert (scores>=cut(scores)).sum()==18
    scores[-20:] = 1000
    assert not (scores>=cut(scores)).any()
    assert cut(np.array([.4]))>.4
    with pytest.raises(ValueError):
        cut(np.array([np.nan]))


def test_023_weights(job):
    a = np.ones((5,28))
    a[2,3] = 2
    y = np.array([0,1,1,1,0])
    hard = np.array([False,True,True,False,False])
    negative = np.array([False,False,False,False,True])
    for name,target in [("H2",[1,2,6,1,1]),("H4",[1,4,12,1,1]),("H2N",[1,2,6,1,2])]:
        w = job["weights"](name,y,a,hard,negative)
        assert w.mean()==pytest.approx(1)
        np.testing.assert_allclose(w/w[0],target)
    with pytest.raises(ValueError):
        job["weights"]("H2",y,a,negative,hard)


def test_023_fold_evidence():
    cfg = config()
    folds = rows("folds")
    assert len(folds)==3 and sum(int(r["n"]) for r in folds)==89827
    assert sum(int(r["groups"]) for r in folds)==cfg["lock"]["summary"]["train"]["groups"]
    for r in folds:
        assert int(r["fit"])+int(r["n"])==89827
        assert max(int(r["svm_fp"]),int(r["trees_fp"]))*1000<=18*int(r["negatives"])
    assert sum(int(r["hard"]) for r in folds)==cfg["hard_positives"]
    for axis in ("path","https","host","total"):
        subset = [r for r in rows("mining") if r["axis"]==axis]
        assert sum(int(r["n"]) for r in subset)==89827
        assert sum(int(r["fn"]) for r in subset)==cfg["hard_positives"]
        assert sum(int(r["fp"]) for r in subset)==cfg["hard_negatives"]


FOLDER = Path("reports/kaggle-023")


def config():
    return json.loads((FOLDER/"hyperparameters.json").read_bytes())


def rows(name):
    with (FOLDER/(name+".csv")).open() as f:
        return list(csv.DictReader(f))


def test_023_locked_selection():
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
        (t,b) for t in ("021","022","H2","H4","H2N") for b in (55,61)}
    for r in budgets:
        assert int(r["fp"])<=int(r["budget"])
        assert int(r["tp"])+int(r["fn"])==910
        assert int(r["fp"])+int(r["tn"])==3090
    best = min((r for r in budgets if r["budget"]=="61" and r["trial"].startswith("H")),
               key=lambda r:(-int(r["tp"]),int(r["fp"]),float(r["brier"]),r["trial"]))
    assert cfg["selected"]==best["trial"]
    assert float(best["threshold"])==pytest.approx(cfg["thresholds"]["b1"])
    assert len(rows("history"))==27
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


def test_pinned_baseline():
    root = Path("docs/specs/training/003-b1-b3-lock")
    lock = json.loads((root/"baseline-b1.json").read_bytes())
    base = json.loads(Path("reports/kaggle-022/hyperparameters.json").read_bytes())
    assert lock["baseline"]=="022" and lock["status"]=="RESEARCH_ONLY"
    assert lock["sha256"]==base["bundle_sha256"]
    assert lock["threshold"]==base["thresholds"]["b1"]
    assert lock["policy_sha"]==base["normalization"]["policy_sha"]
    assert lock["split_sha"]==base["lock"]["hashes"]["split011.npz"]
