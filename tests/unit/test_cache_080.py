import json
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.training.cache_080 import stats80
from phisingml.training.stage_080 import build,cached


ROOT = Path("reports/kaggle-080")


def test_group_intervals_and_one_class():
    r = stats80(np.array([1,0,1,0]),np.array([1,1,2,2]),np.array([1.,1.,0.,0.]))
    assert r["recall"]==r["fpr"]==.5 and r["recall_lo"]==0 and r["recall_hi"]==1
    assert "fpr" not in stats80(np.ones(2),np.arange(2),np.ones(2))


def test_frozen_inputs(tmp_path):
    build(tmp_path)
    pins = json.loads((ROOT/"sha256.json").read_bytes())
    assert hashlib.sha256((tmp_path/"source.py").read_bytes()).hexdigest()==pins["script_lf"]
    for name,sha in pins["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==sha
    meta = json.loads((tmp_path/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"]
    assert not any("comp" in k for k in meta["dataset_sources"]+meta["kernel_sources"])
    assert len([r for r in cached("kaggle-066/url","metrics.csv") if r["part"]=="candidate"])==4


def test_source_profiles():
    data = pd.read_csv(ROOT/"profiles.csv")
    assert not data.duplicated(["source","route","subset"]).any()
    np.testing.assert_allclose(data.tp/data.positive,data.recall)
    np.testing.assert_allclose(data.fp/data.negative,data.fpr)
    for (src,route),rows in data.groupby(["source","route"]):
        ref = rows.set_index("subset")
        cols = ["positive","negative","tp","fp"]
        root = ref.loc["https_root",cols]
        np.testing.assert_allclose(ref.filter(regex="^q",axis=0)[cols].sum(),root)
        if src=="pilot":
            np.testing.assert_allclose(ref.filter(regex="slash$",axis=0)[cols].sum(),root)
            old = pd.read_csv("reports/kaggle-079/metrics.csv")
            exp = old.query("arm=='ROOT' and route==@route and subset=='https_root'")
            np.testing.assert_allclose(root,[1699,967,exp.tp.mean(),exp.fp.mean()])
        else:
            assert tuple(ref.loc["all",["tp","fp"]])=={"validation":(802,60),"uci":(48145,2152)}[src]
