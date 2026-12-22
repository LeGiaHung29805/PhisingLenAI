import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.training.ablation_060 import BLOCKS, select, paired
from phisingml.training.stage_060 import build

ROOT = Path("reports/kaggle-060")


def test_learn_only():
    old = np.array([[1],[2],[3]])
    x = np.array([[1,0,4,4],[2,0,7,7],[9,1,5,9]])
    assert select(old,x,[0,1],range(4)) == [2]
    assert set(BLOCKS["Navigation"]).isdisjoint(BLOCKS["Form"])
    assert set(BLOCKS["Combined"]) == set(range(21))-{3,11}
    y = np.array([0,1,1,0,0])
    b = np.array([1,1,0,0,1],bool)
    assert paired(y,np.arange(5)<4,b,~b) == dict(fixed=1,added=1,rescued=1,lost=1)


def test_private_package(tmp_path):
    out = tmp_path/"job"
    build(out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    code = (out/"ablation.py").read_text()
    assert "hold011" not in code and "pilot_validation(" not in code and "def decisions(" not in code
    assert 'filters=[("split","=","train")]' in code
    sha = json.loads((ROOT/"sha256.json").read_bytes())
    assert hashlib.sha256(code.replace("\n","\r\n").encode()).hexdigest()==sha["script"]
    for name, expected in sha["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected
    hist = pd.read_csv(ROOT/"history.csv")
    assert len(hist)==100 and (hist.cb_iter==180).all()
    assert hist.groupby(["seed","fold"]).trial.nunique().eq(4).all()


def test_thresholds_and_held_replay():
    splits = pd.read_csv(ROOT/"splits.csv")
    for ref in ("047","051"):
        old = pd.read_csv(ROOT.parent/f"kaggle-{ref}/splits.csv").query("seed!=0")
        pd.testing.assert_frame_equal(splits,old[splits.columns].reset_index(drop=True))
    def read(path):
        return pd.read_csv(path,converters={"threshold":float})
    folds = read(ROOT/"folds.csv")
    a = read(ROOT.parent/"kaggle-047/folds.csv").query("budget==15 and seed!=0")
    b = read(ROOT.parent/"kaggle-051/b3.csv").assign(route="B3")
    keys = ["seed","fold","route","part"]
    ref = pd.concat([a,b]).set_index(keys)
    assert len(folds)==650
    assert (folds.threshold.to_numpy()==ref.loc[folds.set_index(keys).index,"threshold"].to_numpy()).all()
    held = folds.query("trial=='base' and part=='held'").set_index(keys).sort_index()
    expected = ref.query("part=='held'").sort_index().assign(trial="base")
    pd.testing.assert_frame_equal(held,expected[held.columns],atol=1e-10,rtol=0)


def test_misses_051():
    ref = pd.read_csv(ROOT.parent/"kaggle-051/misses.csv")
    rows = pd.read_csv(ROOT/"misses.csv").query("cell==-1 and trial=='base'")
    common = rows.query("cohort=='common'")
    for route in ("W25","W50","B3"):
        r = common[common.route==route].sort_values("seed")
        np.testing.assert_array_equal(r.n,ref.both)
        np.testing.assert_array_equal(r.n-r.detected,ref.both if route=="B3" else ref[route+"_common"])
    assert rows.query("cohort=='persistent'").n.eq(327).all()
    repeated = pd.read_csv(ROOT/"repeated.csv").query("cell==-1")
    assert repeated.n.eq(327).all()
    for _, group in repeated.groupby(["trial","route"]):
        assert group.sort_values("minimum").detected.is_monotonic_decreasing


def test_strata_and_paired_counts():
    keys = ["seed","trial","route"]
    cols = ["tp","fp","tn","fn"]
    metrics = pd.read_csv(ROOT/"metrics.csv").set_index(keys).sort_index()
    cells = pd.read_csv(ROOT/"slices.csv")
    assert len(cells)==260 and len(metrics)==65
    for table in (cells,pd.read_csv(ROOT/"folds.csv").query("part=='held'")):
        pd.testing.assert_frame_equal(metrics[cols],table.groupby(keys)[cols].sum())
    idx = ["seed","route","https","root"]
    b = cells.query("trial=='base'").set_index(idx)
    for _, group in cells.query("trial!='base'").groupby("trial"):
        x = group.set_index(idx)
        assert (x.tp-b.loc[x.index].tp==x.rescued-x.lost).all()
        assert (x.fp-b.loc[x.index].fp==x.added-x.fixed).all()


def test_summary_and_population():
    from phisingml.training.summary_060 import summarize
    table = pd.read_csv(ROOT/"summary.csv",index_col=["route","trial"])
    pd.testing.assert_frame_equal(table,summarize(ROOT),atol=1e-9,rtol=0)
    ref = pd.read_csv(ROOT.parent/"kaggle-059/coverage.csv").query("cell>=0 and label>=0")
    cells = pd.read_csv(ROOT/"slices.csv")
    for row in ref.itertuples():
        group = cells[(2*cells.https+cells.root)==row.cell]
        counts = group.tp+group.fn if row.label else group.fp+group.tn
        assert (counts==np.where(group.route=="B3",row.eligible,row.total)).all()
