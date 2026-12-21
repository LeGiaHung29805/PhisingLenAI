import builtins
import csv
import json
from pathlib import Path
import runpy
import symtable

import numpy as np
import pytest

from phisingml.training.stage_030 import build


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


def test_pairs(job):
    from phisingml.datasets.protocol_030 import pairs
    from phisingml.training.b1_020 import encode
    urls = ["http://example.org:8080/abc?test=1","https://example.org:8080/abc?test=1"]
    _,a = encode(urls)
    _,alt = pairs(urls)
    np.testing.assert_equal(alt,a[::-1][:,[0,15,17,21]])
    mask = job["transformed"](a,a[::-1],"MASK")
    assert mask[:,21].sum()==0 and mask[0,0]!=mask[1,0]
    neutral = job["transformed"](a,a[::-1],"NEUTRAL")
    np.testing.assert_equal(neutral[0],neutral[1])
    assert len(set(job["NAMES"]))==28 and job["NAMES"][21]=="https"
