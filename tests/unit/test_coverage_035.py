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


ROOT = Path("reports/kaggle-035")


def test_previous_and_partitions(job):
    import pandas as pd

    previous = ROOT.with_name("kaggle-034")
    cfg = json.loads((ROOT/"hyperparameters.json").read_bytes())
    ref = json.loads((previous/"hyperparameters.json").read_bytes())
    assert cfg["run"]=="035" and cfg["baseline_sha"]==job["CFG"]["bundle_sha256"]
    assert cfg["b3"]==ref["b3"] and cfg["weights"]["FULL"]==ref["weights"]["FULL"]
    for name in ("FULL_metrics.csv","FULL_splits.csv","replay.csv"):
        pd.testing.assert_frame_equal(pd.read_csv(ROOT/name),pd.read_csv(previous/name),rtol=0,atol=1e-10)
    d = pd.read_csv(ROOT/"coverage.csv")
    metrics = pd.read_csv(ROOT/"FULL_metrics.csv",dtype={"fold":str})
    splits = pd.read_csv(ROOT/"FULL_splits.csv")
    assert not d.duplicated(["fold","feature","cell"]).any()
    assert set(d.feature)==set(job["NAMES"])|{"grid","lex022","host026","path026"}
    for label,err in (("pos","fn"),("neg","fp")):
        assert (d["groups_"+label]<=d["fit_"+label]).all()
        assert (d["error_groups_"+label]<=d[err]).all()
        assert (d["error_groups_"+label]<=d["held_groups_"+label]).all()
    for fold,part in d.groupby("fold"):
        assert len(part.query("feature=='grid'"))==32
        fit = splits[(splits.fold==fold)&(splits.part=="fit")].iloc[0]
        m = metrics.query("model=='AVG' and limit=='primary'").set_index("fold").loc[str(fold)]
        totals = part.groupby("feature").sum(numeric_only=True)
        assert len(totals)==32
        assert (totals.fit_pos==fit.positive).all()
        assert (totals.fit_neg==fit.n-fit.positive).all()
        for key in ("tp","fp","tn","fn"):
            assert (totals[key]==m[key]).all()


def test_support():
    import pandas as pd

    for file,key in (("fixed","feature"),("support","support")):
        d = pd.read_csv(ROOT/(file+".csv"))
        for _,part in d.groupby(key):
            assert part[["tp","fp","tn","fn"]].sum().tolist()==[19499,1240,65880,3208]
            assert part.held_pos.sum()==22707 and part.held_neg.sum()==67120
    df = pd.read_csv(ROOT/"fixed.csv")
    https = df[df.cell.str.startswith("https_") & ~df.cell.str.startswith("https_root")]
    assert https.fn.sum()==1540
    assert df[df.cell.str.startswith("http_root")].fp.sum()==189
