import builtins
import json
from pathlib import Path
import runpy
import symtable

import numpy as np
import pytest

from phisingml.training.stage_032 import build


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


def test_sample_weights(job):
    from phisingml.training.b1_020 import encode
    _,a = encode(["https://example.org","http://example.org/ab",
                  "https://example.org/a/b?x=1","https://example.org/?x=2"])
    y = np.array([1,0,1,1])
    before = a.copy()
    assert job["FACTORS"]=={"FULL":3,"UNIFORM":1}
    assert np.allclose(job["fit_weights"]("FULL",y,a),np.array([1,1,3,1])/1.5)
    assert np.array_equal(job["fit_weights"]("UNIFORM",y,a),np.ones(4))
    assert np.array_equal(a,before)
