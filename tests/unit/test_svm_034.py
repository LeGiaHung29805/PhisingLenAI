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


ROOT = Path("reports/kaggle-034")


def test_replay_and_trees(job):
    import pandas as pd

    cfg = json.loads((ROOT/"hyperparameters.json").read_bytes())
    previous = ROOT.with_name("kaggle-033")
    ref = json.loads((previous/"hyperparameters.json").read_bytes())
    assert cfg["run"]=="034" and cfg["svm_mask_column"]==21
    assert cfg["baseline_sha"]==job["CFG"]["bundle_sha256"]
    for key in ("b3","svm","forest","fusion","channels","numeric_scale"):
        assert cfg[key]==ref[key]
    for name in ("FULL_metrics.csv","replay.csv"):
        pd.testing.assert_frame_equal(pd.read_csv(ROOT/name),pd.read_csv(previous/name),
                                      rtol=0,atol=1e-10)
    splits = pd.read_csv(previous/"FULL_splits.csv")
    for variant in job["FACTORS"]:
        pd.testing.assert_frame_equal(pd.read_csv(ROOT/f"{variant}_splits.csv"),splits)
        assert cfg["weights"][variant]==ref["weights"]["FULL"]
        history = pd.read_csv(ROOT/f"{variant}_history.csv")
        threshold = history.query("part == 'threshold'")
        assert len(history)==60 and len(threshold)==20
        assert (threshold.fp<=threshold.budget).all()
    checks = pd.read_csv(ROOT/"tree_checks.csv")
    pd.testing.assert_frame_equal(checks[["fold","part","n"]],
                                  splits.query("part!='fit'").reset_index(drop=True)[["fold","part","n"]])
    assert checks.max_delta.between(0,1e-10).all()


def test_paired_groups():
    import pandas as pd

    data = pd.read_csv(ROOT/"slices.csv",dtype={"model":str})
    assert len(data)==600
    index = ["fold","model","group"]
    base = data.query("variant=='FULL'").set_index(index).sort_index()
    mask = data.query("variant=='SVM_MASK'").set_index(index).sort_index()
    assert base.index.is_unique and base.index.equals(mask.index)
    assert base.positive.equals(mask.positive) and base.negative.equals(mask.negative)
    assert (mask.tp-base.tp).equals(mask.rescued-mask.lost)
    assert (mask.fp-base.fp).equals(mask.added_fp-mask.removed_fp)
    for label,group in data.groupby("variant"):
        metrics = pd.read_csv(ROOT/f"{label}_metrics.csv",dtype=str)
        for row in metrics.query("limit=='primary'").itertuples():
            part = group[(group.model==row.model)&(group.group=="all")]
            if row.fold!="all":
                part = part[part.fold==int(row.fold)]
            assert part.tp.sum()==int(row.tp) and part.fp.sum()==int(row.fp)
            assert part.positive.sum()==int(row.tp)+int(row.fn)
            assert part.negative.sum()==int(row.fp)+int(row.tn)
    sums = pd.read_csv(ROOT/"summary.csv",dtype={"model":str}).set_index(["variant","model","group"])
    for name in ("tp","fp","rescued","lost","added_fp","removed_fp"):
        assert sums[name].sort_index().equals(data.groupby(["variant","model","group"])[name].sum())
