import builtins
import csv
import json
from pathlib import Path
import runpy
import symtable

import numpy as np
import pytest

from phisingml.training.stage_022 import build


def test_packaged_fusion(tmp_path):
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
    models = dict(job["candidates"]())
    assert len(models)==7
    assert all(m[-1].max_iter == 2000 and m[-1].solver == "lbfgs" for m in models.values())
    assert job["CFG"]["selected"]=="B"
    rows = []
    inputs = np.array([[1,1],[1,0],[0,1],[0,0]])
    truth = np.array([1,1,1,0])
    job["disagreements"](rows,"fixture",truth,np.arange(4),np.ones((4,28)),inputs,
                         inputs[:,0]>0,inputs[:,1]>0,dict(svm=.5,trees=.5))
    assert [r["n"] for r in rows]==[1,1,1,1]
    assert rows[1]["lost"]==rows[2]["recovered"]==rows[2]["https_fn021"]==1


def test_022_results():
    folder = Path("reports/kaggle-022")
    def rows(name):
        with (folder/(name+".csv")).open() as f:
            return list(csv.DictReader(f))

    cfg = json.loads((folder/"hyperparameters.json").read_bytes())
    base = json.loads(Path("reports/kaggle-021/hyperparameters.json").read_bytes())
    for k in ("b3","svm","forest","normalization","lock","pilot_split","external_hashes"):
        assert cfg[k]==base[k]
    assert cfg["base_sha"]==base["bundle_sha256"]
    assert cfg["thresholds"]["b3"]==base["thresholds"]["b3"]
    assert cfg["pair_count"]==10323 and cfg["pair_flips"]==0
    assert sum(m["fit"] for m in cfg["trials"].values())==7
    comp = rows("comparison")
    assert len(comp)==32
    val = [r for r in comp if r["split"]=="validation"]
    assert {(r["trial"], int(r["budget"])) for r in val} == {
        (name,b) for name in cfg["trials"] for b in (55,61)}
    for r in val:
        assert int(r["fp"]) <= int(r["budget"])
        assert int(r["tp"]) + int(r["fn"]) == 910
        assert int(r["fp"]) + int(r["tn"]) == 3090
    best = min((r for r in val if r["budget"]=="61"),
               key=lambda r:(-int(r["tp"]),int(r["fp"]),float(r["brier"]),r["trial"]))
    assert cfg["selected"] == best["trial"]
    assert float(best["threshold"]) == pytest.approx(cfg["thresholds"]["b1"])
    metrics = {(r["source"],r["model"]):r for r in rows("metrics")}
    assert len(metrics)==7 and not metrics["rmit","B1"]["fpr"]
    for k,n in zip(("tp","fp","tn","fn"),(501,12,920,110)):
        assert float(metrics["validation","B1"][k])==int(best[k])
        assert float(metrics["pilot","B3"][k])==n
        assert float(metrics["pilot","B3+B1"][k])==n+float(metrics["pilot","fallback"][k])
    val_groups = [r for r in rows("disagreements") if r["source"]=="validation"]
    for k,n in (("fn021",111),("https_fn021",111),("fp021",54),("n",4000),
                ("fp022",int(best["fp"])),("fn022",int(best["fn"]))):
        assert sum(int(r[k]) for r in val_groups)==n
    for r in rows("disagreements"):
        assert int(r["fn021"])-int(r["recovered"])+int(r["lost"])==int(r["fn022"])
    for tag in ("validation","pilot","uci","rmit"):
        splits = [r for r in rows("strata") if r["source"]==tag and r["component"]=="combined"
                  and r["path"]!="all"]
        for k in ("tp","fp","tn","fn"):
            assert sum(float(r[k] or 0) for r in splits) == float(metrics[tag,"B1"][k] or 0)
