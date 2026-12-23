import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from phisingml.training.stage_transfer_066 import build as url
from phisingml.training.stage_shift_066 import build as html
from phisingml.training.shift_066 import allowed66
from phisingml.training.transfer_066 import intervals

ROOT = Path("reports/kaggle-066")
COLS = ["n","tp","fp","tn","fn"]


@pytest.mark.parametrize("part,build",[("url",url),("html",html)])
def test_provenance(tmp_path,part,build):
    folder = ROOT/part
    dest = tmp_path/part
    build(dest)
    meta = json.loads((dest/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    script = (dest/meta["code_file"]).read_text()
    assert "hold011" not in script and "def decisions(" not in script
    assert 'filters=[("split","=","train")]' in script
    sha = json.loads((folder/"sha256.json").read_bytes())
    assert hashlib.sha256(script.replace("\n","\r\n").encode()).hexdigest()==sha["script"]
    for name,expected in sha["files"].items():
        assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==expected


def test_exclude_entire_group_and_one_class():
    assert allowed66(np.array([3,4,3,5]),np.array([True,False,False,False])).tolist()==[False,True,False,True]
    assert intervals(np.ones(4),np.ones(4),np.arange(4))==dict(recall_lo=1,recall_hi=1)


def test_url_replay():
    data = pd.read_csv(ROOT/"url/metrics.csv")
    baseline = pd.read_csv(ROOT.parent/"kaggle-022/metrics.csv").set_index("source")
    external = data.query("part=='all' and arm=='B1_022'").set_index("target")
    assert np.isnan(external.loc["rmit","fpr"])
    assert len(external)==2
    np.testing.assert_equal(external[COLS].values,baseline.loc[external.index,COLS].values)
    old = pd.read_csv(ROOT.parent/"kaggle-040/metrics.csv").query("fold==-1 and view=='all'")
    for row in old[old["mode"]!="both"].itertuples():
        m = (data.arm=="host_"+row.mode)&(data.target==row.source)&(data.part=="all")
        assert data.loc[m,COLS].values.tolist()==[[getattr(row,k) for k in COLS]]
    cuts = pd.read_csv(ROOT.parent/"kaggle-040/splits.csv").query("mode!='both'")
    pd.testing.assert_frame_equal(pd.read_csv(ROOT/"url/splits.csv")[["mode","fold","cut"]],
                                  cuts[["mode","fold","cut"]].reset_index(drop=True))


def test_paired_holdout_and_thresholds():
    folder = ROOT/"html"
    old = ROOT.parent/"kaggle-065"
    split = pd.read_csv(folder/"splits.csv")
    reference = pd.read_csv(old/"grouped_splits.csv")
    links = split.merge(reference,on=["seed","fold","role"],validate="many_to_one")
    assert len(links)==300
    paired = (links["mode"]=="base")|links.role.isin(["tune","held"])
    assert (links.sha256_x==links.sha256_y).equals(paired)
    assert (links.n_x[~paired]<links.n_y[~paired]).all()
    folds = pd.read_csv(folder/"folds.csv")
    locked = pd.read_csv(old/"grouped_folds.csv").query("part=='held'")
    matches = folds.merge(locked,on=["seed","fold","route","threshold"],validate="many_to_one")
    assert len(matches)==len(folds)==500
    keys = ["seed","route","cohort","mode"]
    scores = pd.read_csv(folder/"metrics.csv").query("subset=='all'")
    pd.testing.assert_frame_equal(folds.groupby(keys)[COLS].sum(),scores.set_index(keys)[COLS].sort_index())
    assert scores.groupby(keys[:-1]).n.nunique().eq(1).all()
    assert scores.query("route!='B3'").groupby("cohort").n.first().to_dict()==dict(pilot=10889,future=3730,non_en=2662)
    ref = pd.read_csv(old/"grouped_metrics.csv")
    for df in (ref,scores.query("cohort=='pilot'")):
        assert len(df)==20
    pd.testing.assert_frame_equal(ref.set_index(keys[:2])[COLS].sort_index(),
                                  scores.query("cohort=='pilot'").set_index(keys[:2])[COLS].sort_index())
