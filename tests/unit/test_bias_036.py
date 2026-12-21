import builtins
import json
from pathlib import Path
import runpy
import symtable

import numpy as np
import pytest

from phisingml.training.stage_036 import build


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


def test_probe(job,monkeypatch):
    monkeypatch.setitem(job["probe036"].__globals__,"usage",lambda: {})
    c = np.tile([0,1,0,1],10)
    y = np.tile([0,0,1,1],10)
    store = dict(cohort=c,probe=np.full(40,np.nan),folds=[])
    job["probe036"](store,0,np.arange(32),np.arange(32,40),np.tile(c[:,None],(1,28)),y)
    assert np.isnan(store["probe"][:32]).all()
    assert [row["auc"] for row in store["folds"]]==[1,1]


ROOT = Path("reports/kaggle-036")


def test_replay(job):
    import pandas as pd

    previous = ROOT.with_name("kaggle-035")
    cfg = json.loads((ROOT/"hyperparameters.json").read_bytes())
    ref = json.loads((previous/"hyperparameters.json").read_bytes())
    assert cfg["run"]=="036" and cfg["baseline_sha"]==job["CFG"]["bundle_sha256"]
    assert cfg["b3"]==ref["b3"] and cfg["weights"]==ref["weights"]
    assert cfg["source"]==json.loads(Path("reports/source-024.json").read_bytes())
    for name in ("FULL_metrics.csv","FULL_splits.csv","replay.csv","coverage.csv"):
        pd.testing.assert_frame_equal(pd.read_csv(ROOT/name),pd.read_csv(previous/name),rtol=0,atol=1e-10)


def test_cohort_counts():
    import pandas as pd

    d = pd.read_csv(ROOT/"cohorts.csv").set_index(["cohort","part"])
    counts = ["n","tp","fp","tn","fn"]
    assert d.index.is_unique
    assert (d.loc["pilot",counts]+d.loc["fresh",counts]).equals(d.loc["all",counts])
    assert d.loc[("all","all"),counts].tolist()==[89827,19499,1240,65880,3208]
    for cohort in ("pilot","fresh","all"):
        part = d.loc[cohort,counts]
        for keys in (["http_root","http_other","https_root","https_other"],
                     ["risky","ordinary"],["query","no_query"],["subdomain","no_subdomain"]):
            assert part.loc[keys].sum().equals(part.loc["all"])
    probes = pd.read_csv(ROOT/"probe_folds.csv")
    assert probes.auc.between(0,1).all() and len(probes)==10
    assert probes.groupby("label").fold.nunique().eq(5).all()
    assert probes.held.sum()==89827 and probes.held_pilot.sum()==d.loc[("pilot","all"),"n"]
    auc = pd.read_csv(ROOT/"pilot_auc.csv")
    assert len(auc)==58 and auc.pilot_auc.between(0,1).all()
    stats = pd.read_csv(ROOT/"feature_stats.csv")
    assert len(stats)==168 and stats.label_auc.between(0,1).all()
    assert (stats.nonzero<=stats.n).all()
    labels = pd.read_csv(ROOT/"labels.csv").set_index("subset")
    assert labels[["missing","mismatch","conflicting","unique_match","multiple_same"]].sum(axis=1).equals(labels.n)
    assert labels.loc["pilot","n"]+labels.loc["fresh","n"]==89827
    collisions = pd.read_csv(ROOT/"collisions.csv")
    assert (collisions.unique_keys+collisions.extra_rows==89827).all()
