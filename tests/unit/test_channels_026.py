import builtins
import csv
import json
from pathlib import Path
import runpy
import symtable

import numpy as np
import pytest

from phisingml.training.stage_026 import build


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


def test_channels(job):
    from phisingml.training.b1_026 import channels
    from phisingml.training.b1_020 import encode
    urls = ["https://example.org","https://example.org/","https://example.org/foo",
            "https://example.net/foo","https://example.net/foo?a=1"]
    x = channels(urls)
    assert x.shape==(5,2**21)
    assert (x[0]!=x[1]).nnz==0 and (x[3]!=x[4]).nnz==0
    assert (x[0,:2**20]!=x[2,:2**20]).nnz==0 and x[0,2**20:].nnz==0
    assert (x[2,2**20:]!=x[3,2**20:]).nnz==0
    assert (x[2,:2**20]!=x[3,:2**20]).nnz>0
    old,a = encode(urls)
    keys = np.asarray(list(job["fingerprints"](old,a)),dtype="S64")
    unique,ix = np.unique(keys,return_index=True)
    assert (job["remap"]((unique,x[ix]),old,a)!=x).nnz==0
    with pytest.raises(AssertionError):
        job["remap"]((unique[1:],x[ix[1:]]),old,a)


def test_ratios(job):
    from scipy.sparse import csr_matrix
    keep = np.zeros(2**21,bool)
    keep[[1,-1]] = True
    x = csr_matrix([[.6,.8]])
    for trial,ratio in [("HP",.75),("H",1.5),("P",.375)]:
        v = job["weighted"](x,keep,trial).toarray()[0]
        assert np.linalg.norm(v)==pytest.approx(1.)
        assert v[0]/v[1]==pytest.approx(ratio)
