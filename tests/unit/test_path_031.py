import builtins
import csv
import json
from pathlib import Path
import runpy
import symtable

import numpy as np
import pytest

from phisingml.training.stage_031 import build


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


def test_masks(job):
    from phisingml.training.b1_020 import encode
    from phisingml.training.b1_026 import channels
    urls = ["https://example.org","http://example.org/ab","https://example.org/a/b?x=1"]
    _,a = encode(urls)
    assert job["proxies"](a,channels(urls))["length_from_path_counts"]==3
    for name,cols in job["DROP"].items():
        out = job["ablate"](a,name)
        assert np.array_equal(np.flatnonzero((out!=a).any(axis=0)),cols)
        assert not np.shares_memory(a,out)
    groups = job["groups_for"](a)
    assert groups["root"].sum()==1 and groups["https_other"].sum()==1
    assert not (groups["http_all"]&groups["https_all"]).any()
