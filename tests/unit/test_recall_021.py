import builtins
import csv
import json
from pathlib import Path
import runpy
import symtable

import numpy as np
import pytest

from phisingml.training.stage_021 import build


def test_021_job_and_rules(tmp_path):
    path = tmp_path / "job"
    build(path)
    meta = json.loads((path/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    assert all("confirm" not in name for name in meta["dataset_sources"])
    tree = symtable.symtable((path/"train.py").read_text(),"train.py","exec")
    known = set(tree.get_identifiers()) | set(dir(builtins))
    assert not {s.get_name() for f in tree.get_children() for s in f.get_symbols()
                if s.is_global() and s.get_name() not in known}
    job = runpy.run_path(str(path/"train.py"))
    a = np.zeros((4,28))
    a[:,3] = [1,1,3,5]
    a[:,5] = 1
    a[:,21] = [1,1,0,1]
    y = np.array([0,1,1,0])
    weights = job["trial_weights"]
    assert weights("A",y,a) is None
    for name, target in [("B",[1,1,3,1]),("C",[1,3,1,1])]:
        w = weights(name,y,a)
        assert w.mean() == pytest.approx(1)
        np.testing.assert_allclose(w/w[0],target)
    a[0,3] = 0
    with pytest.raises(ValueError):
        weights("B",y,a)
    order = job["rank"]
    ref = dict(tp=800,fp=55,brier=.10,trial="A")
    assert order(dict(ref,tp=801)) < order(ref) < order(dict(ref,trial="B"))
    assert order(dict(ref,fp=54)) < order(ref) < order(dict(ref,brier=.11))


def test_021_group_recall(tmp_path):
    path = tmp_path / "job"
    build(path)
    job = runpy.run_path(str(path/"train.py"))
    rows = []
    job["diagnose"](rows,"validation","021",np.array([1,1,1,0]),np.zeros((4,28)),
                    np.array([1,1,2,3]),{"combined":np.array([.9,.8,.1,.2])},{"combined":.5})
    total, = [r for r in rows if r["axis"]=="total"]
    assert total["positive_groups"] == 2 and total["macro_group_recall"] == .5
    assert total["recall"] == pytest.approx(2/3)
    assert total["fn"] == 1 and total["fp"] == 0


def test_021_evidence():
    folder = Path("reports/kaggle-021")
    def rows(name):
        with (folder/(name+".csv")).open() as f:
            return list(csv.DictReader(f))

    cfg = json.loads((folder/"hyperparameters.json").read_bytes())
    base = json.loads(Path("reports/kaggle-020/hyperparameters.json").read_bytes())
    for k in ("b3","normalization","lock","tfidf","pilot_split","external_hashes"):
        assert cfg[k] == base[k]
    assert cfg["thresholds"]["b3"] == base["thresholds"]["b3"]
    assert cfg["pair_count"] == 10323 and cfg["pair_flips"] == 0
    history = rows("history")
    assert len(history) == 27
    assert {(r["trial"],int(r["trees"]),r["split"]) for r in history} == {
        (name,trees,split) for name in "ABC" for trees in (64,200,400)
        for split in ("train","calibration","validation")}
    budgets = rows("budgets")
    assert {(r["trial"],int(r["budget"])) for r in budgets} == {
        (name,b) for name in "ABC" for b in (46,55,61)}
    for r in budgets:
        assert int(r["fp"]) <= int(r["budget"])
        assert int(r["tp"]) + int(r["fn"]) == 910
        assert int(r["fp"]) + int(r["tn"]) == 3090
    best = min((r for r in budgets if r["budget"]=="55"),
               key=lambda r:(-int(r["tp"]),int(r["fp"]),float(r["brier"]),r["trial"]))
    assert cfg["selected"] == best["trial"]
    assert float(best["threshold"]) == pytest.approx(cfg["thresholds"]["b1"])
    metrics = {(r["source"],r["model"]):r for r in rows("metrics")}
    assert len(metrics) == 7 and not metrics["rmit","B1"]["fpr"]
    for k, n in zip(("tp","fp","tn","fn"),(501,12,920,110)):
        assert float(metrics["validation","B1"][k]) == int(best[k])
        assert float(metrics["pilot","B3"][k]) == n
        assert float(metrics["pilot","B3+B1"][k]) == n + float(metrics["pilot","fallback"][k])
    for tag in ("validation","pilot","uci","rmit"):
        splits = [r for r in rows("strata") if r["source"]==tag and r["component"]=="combined"
                  and r["path"]!="all"]
        for k in ("tp","fp","tn","fn"):
            assert sum(float(r[k] or 0) for r in splits) == float(metrics[tag,"B1"][k] or 0)
    for version in ("020","021"):
        for axis in ("path","host","https","total"):
            matched = [r for r in rows("errors") if r["axis"]==axis and r["version"]==version
                       and r["component"]=="combined" and r["source"]=="validation"]
            assert sum(int(r["fn"]) for r in matched) == (129 if version=="020" else int(best["fn"]))
