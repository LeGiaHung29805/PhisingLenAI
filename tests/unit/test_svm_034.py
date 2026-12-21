import builtins
import json
from pathlib import Path
import runpy
import symtable

import numpy as np
import pytest

from phisingml.training.stage_034 import build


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


def test_mask(job):
    from phisingml.training.b1_020 import encode
    _,a = encode(["http://example.org","https://example.org/path"])
    before = a.copy()
    masked = job["svm_view"](a,"SVM_MASK")
    assert np.array_equal(np.argwhere(a!=masked),[[1,21]])
    assert np.array_equal(job["svm_view"](a,"FULL"),before)
    assert job["FACTORS"]=={"FULL":3,"SVM_MASK":3}
    assert np.allclose(job["trial_weights"]("B",np.array([0,1]),a),[.5,1.5])
