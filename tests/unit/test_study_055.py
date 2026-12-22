from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd
import pytest

from phisingml.training.stage_055 import build
from phisingml.training.study_055 import interactions, passes

ROOT = Path("reports/kaggle-055")


def test_semantics_and_gate():
    x = np.zeros((3,62))
    x[0,[32,33,35,48,61,46,26,42,31]] = 1
    x[1] = x[0]
    x[1,[36,56]] = 1
    x[2] = x[0]
    x[2,[32,33]] = 0
    blocks = interactions(x)
    assert all(b[0].all() and not b[2].any() for b in blocks.values())
    assert list(blocks["C"][1])==[True,False,False]
    with pytest.raises(ValueError):
        interactions(x[:,:28])
    x[0,0] = np.nan
    with pytest.raises(ValueError):
        interactions(x)
    assert passes(101,1,100,100,2,2)
    assert not passes(101,2,100,100,2,2)
    assert not passes(101,1,100,100,3,2)


def test_evidence(tmp_path):
    out = tmp_path/"job"
    build(out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["kernel_sources"]
    code = (out/"study.py").read_text()
    assert "hold011" not in code and "pilot_validation(" not in code
    sha = json.loads((ROOT/"sha256.json").read_bytes())
    assert hashlib.sha256(code.replace("\n","\r\n").encode()).hexdigest()==sha["script"]
    for name,value in sha["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value
    assert any("DONE" in r["data"] for r in json.loads((ROOT/"kaggle-log.json").read_bytes()))
    hist = pd.read_csv(ROOT/"history.csv")
    assert (hist.cb_iter==180).all() and (hist.groupby("trial").size()==25).all()
    coverage = pd.read_csv(ROOT/"coverage.csv")
    assert len(coverage)==9 and (coverage.present==coverage.positive+coverage.negative).all()


def test_paired_trials():
    old = ROOT.parent/"kaggle-051"
    pd.testing.assert_frame_equal(pd.read_csv(ROOT/"splits.csv"),pd.read_csv(old/"splits.csv"))
    f = pd.read_csv(ROOT/"folds.csv")
    ref = pd.read_csv(old/"folds.csv")
    base = f.query("trial=='base'").reset_index(drop=True)
    pd.testing.assert_frame_equal(base[ref.columns],ref,atol=1e-10,rtol=0)
    tune = f.query("part=='tune'")
    assert (1000*tune.fp<15*(tune.fp+tune.tn)).all()
    held = f.query("part=='held' and route!='B1'")
    keys = ["seed","trial","route"]
    cols = ["tp","fp","tn","fn"]
    m = pd.read_csv(ROOT/"metrics.csv").set_index(keys).sort_index()
    for table in (held,pd.read_csv(ROOT/"slices.csv")):
        pd.testing.assert_frame_equal(m[cols],table.groupby(keys)[cols].sum())
    first = m.xs((47,"W25"),level=["seed","route"])
    b = first.loc["base"]
    selected = "".join(n for n in "ABC" if passes(first.loc[n].tp,first.loc[n].fp,6592,b.tp,
                                                  first.loc[n].violations,b.violations))
    assert selected==json.loads((ROOT/"hyperparameters.json").read_bytes())["screen"]
    assert selected in first.index
