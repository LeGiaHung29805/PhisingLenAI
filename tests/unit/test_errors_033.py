import builtins
import json
from pathlib import Path
import runpy
import symtable

import numpy as np
import pytest

from phisingml.training.stage_033 import build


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


def test_protocol_groups(job):
    from phisingml.training.b1_020 import encode
    _,a = encode(["http://example.org","http://example.org/ab",
                  "https://example.org/a/b?x=1","https://example.org/?x=2"])
    masks = dict(job["strata"](a))
    assert job["FACTORS"]=={"FULL":3}
    assert masks["https_other","query"].tolist()==[False,False,True,False]
    assert masks["http_root","all"].tolist()==[True,False,False,False]
    assert "AVG" in job["METHODS"]


def test_replay_and_diagnostics(job):
    import pandas as pd

    root = Path("reports/kaggle-033")
    prev = root.with_name("kaggle-032")
    cfg = json.loads((root/"hyperparameters.json").read_bytes())
    assert cfg["run"]=="033" and cfg["baseline_sha"]==job["CFG"]["bundle_sha256"]
    assert cfg["b3"]==job["CFG"]["b3"]
    assert cfg["weights"]["FULL"]==json.loads((prev/"hyperparameters.json").read_bytes())["weights"]["FULL"]
    for name in ("FULL_metrics.csv","FULL_splits.csv","replay.csv"):
        pd.testing.assert_frame_equal(pd.read_csv(root/name),pd.read_csv(prev/name),rtol=0,atol=1e-10)
    d = pd.read_csv(root/"diagnostics.csv")
    assert len(d)==190 and not d.duplicated(["target","fold","part","label"]).any()
    assert (d.near<=d.errors).all() and (d.error_groups<=d.errors).all()
    for mode in ("flag","svm","trees","both"):
        assert (d[mode+"_fixed"]<=d.errors).all()
        assert (d[mode+"_new"]<=d.n-d.errors).all()
    ref = pd.read_csv(prev/"slices.csv").query("variant=='FULL' and model=='AVG'").set_index(["group","fold"])
    for (target,fold,label),block in d.groupby(["target","fold","label"]):
        part = block.set_index("part")
        row = part.loc["all"]
        base = ref.loc[target,fold]
        assert row.n==(base.positive if label else base.negative)
        assert row.errors==(base.positive-base.tp if label else base.fp)
        splits = [["query","no_query"],["subdomain","no_subdomain"],["host_short","host_medium","host_long"]]
        if target=="https_other":
            splits.append(["short","medium","long"])
        for keys in splits:
            for field in ("fit","n","errors","near","both_fixed","both_new"):
                assert row[field]==part.loc[keys,field].sum()
    summary = pd.read_csv(root/"diagnostic_summary.csv").set_index(["target","part","label"])
    grouped = d.groupby(["target","part","label"])
    for field in ("n","errors","error_groups","near","both_fixed","both_new","svm_fixed","trees_fixed","flag_fixed"):
        assert summary[field].equals(grouped[field].sum())
    assert summary.max_errors.equals(grouped.max_errors.max())
