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
