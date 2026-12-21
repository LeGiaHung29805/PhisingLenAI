import builtins
import csv
import json
from pathlib import Path
import runpy
import symtable

import numpy as np
import pytest

from phisingml.training.stage_024 import build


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


def test_024_fold_evidence():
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


FOLDER = Path("reports/kaggle-024")


def config():
    return json.loads((FOLDER/"hyperparameters.json").read_bytes())


def rows(name):
    with (FOLDER/(name+".csv")).open() as f:
        return list(csv.DictReader(f))


def test_024_locked_selection():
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
        (t,b) for t in ("021","022","S","L","SL") for b in (55,61)}
    for r in budgets:
        assert int(r["fp"])<=int(r["budget"])
        assert int(r["tp"])+int(r["fn"])==910
        assert int(r["fp"])+int(r["tn"])==3090
    best = min((r for r in budgets if r["budget"]=="61" and r["trial"] in ("S","L","SL")),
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



def test_features(job):
    from phisingml.training.b1_020 import encode
    from phisingml.training.b1_024 import extend
    x,a = encode(["https://example.org","https://example.org/","https://example.org/a?a=b"])
    for trial in ("S","L","SL"):
        b = job["extend"](x,a,trial)
        assert b.shape == (3,28+8*len(trial))
        np.testing.assert_array_equal(b[0],b[1])
        np.testing.assert_array_equal(b[:,:28],a)
        np.testing.assert_array_equal(b[2:],extend(x[2:],a[2:],trial))
    with pytest.raises(ValueError):
        extend(x,a,"H2")

def test_audit(job):
    from phisingml.training.b1_020 import encode
    x,a = encode(["https://example.org/"]*6)
    key = next(job["fingerprints"](x,a)).encode()
    source = dict(keys=[key]*6,groups=[1,2,2,3,3,4],labels=[1,1,1,1,0,0])
    y = np.array([1]*5+[0])
    hard,pos,neg = job["label_audit"](x,a,y,np.array([1,2,3,4,5,3]),y==1,source)
    assert [hard[k] for k in ("unique_match","multiple_same","conflicting","mismatch","missing")]==[1]*5
    assert hard["group_mixed_rows"]==1 and pos["full_mixed_rows"]==5
    assert neg["conflicting"]==1 and neg["lexical_mixed_keys"]==1


def test_source(job):
    cfg = config()
    assert cfg["features_sha"]==job["FEATURE_SHA"]
    assert cfg["source"]==job["SOURCE"]
    assert cfg["source"]["revision"]==cfg["lock"]["revision"]
    hard,pos,neg = rows("label_audit")
    assert int(hard["n"])==cfg["hard_positives"]==2762
    assert int(hard["groups"])==2225
    assert int(pos["n"])+int(neg["n"])==89827
    assert int(hard["missing"])==0
    for row in (hard,pos,neg):
        assert int(row["mismatch"])==0
        assert sum(int(row[k]) for k in ("unique_match","multiple_same","conflicting","missing"))==int(row["n"])
        assert int(row["full_mixed_rows"]) <= min(int(row[k+"_mixed_rows"]) for k in ("lexical","numeric"))
