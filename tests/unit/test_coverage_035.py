import builtins
import json
from pathlib import Path
import runpy
import symtable

import numpy as np
import pytest

from phisingml.training.stage_035 import build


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


def test_coverage(job):
    from scipy.sparse import csr_matrix
    a = np.array([2.,4.,8.,-1.,20.])
    i,_,edges = job["bins035"](a,np.arange(3))
    assert edges==[2,3,4,6,8] and i.tolist()==[1,2,4,0,5]
    m = csr_matrix([[0,0],[1,2],[1,1],[9,1]])
    assert job["retained035"](m,np.array([True,False])).tolist()==[0,1,2,3]
    assert len(job["NAMES"])==28
    x = np.zeros((3,28))
    x[:,3] = [1,11,31]
    x[2,[4,6,21]] = 1
    ix,names = job["grid035"](x)
    assert len(names)==32 and ix.tolist()==[0,8,31]
