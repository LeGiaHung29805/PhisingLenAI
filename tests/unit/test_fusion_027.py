import builtins
import csv
import json
from pathlib import Path
import runpy
import symtable

import numpy as np
import pytest

from phisingml.training.stage_027 import build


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


def test_combine(job):
    z = np.array([[2.,-2.,.4],[-1.,1.,.7]])
    for trial,first in [("AVG",[0,0]),("MIX",[1,-.5])]:
        x = job["combine"](trial,z)
        np.testing.assert_allclose(x[:,0],first)
        np.testing.assert_allclose(x[:,1],z[:,2])
    np.testing.assert_equal(job["combine"]("TRI",z),z)
    np.testing.assert_equal(job["combine"]("GAP",z)[:,3],[4,2])
    with pytest.raises(ValueError):
        job["combine"]("AVG",z[:,:2])


def test_disagreement(job):
    z = np.array([[int(bit) for bit in format(i,"03b")] for i in range(8)]+[[0,0,0]])
    rows = job["disagreement"](0,z,np.array([1]*8+[0]),np.arange(9))
    assert [r["pattern"] for r in rows]==[format(i,"03b") for i in range(8)]
    assert [r["positive"] for r in rows]==[1]*8
    assert [r["negative"] for r in rows]==[1]+[0]*7
