import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.datasets.dom_059 import NAMES
from phisingml.training.stage_059 import build

ROOT = Path("reports/kaggle-059")


def test_private_contract_and_hashes(tmp_path):
    out = tmp_path/"job"
    build(ROOT/"dom059.json",out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["kernel_sources"]
    code = (out/"coverage.py").read_text()
    assert ".fit(" not in code and "hold011" not in code and "pilot_validation(" not in code
    sha = json.loads((ROOT/"sha256.json").read_bytes())
    assert hashlib.sha256(code.replace("\n","\r\n").encode()).hexdigest()==sha["script"]
    for name,value in sha["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value
    assert any("DONE" in r["data"] for r in json.loads((ROOT/"kaggle-log.json").read_bytes()))
    run = json.loads((ROOT/"run.json").read_bytes())
    assert not run["fit"] and run["source"]==json.loads((ROOT/"dom059.json").read_bytes())
    assert len(run["source"]["shards"])==6 and all(k.startswith("train-") for k in run["source"]["shards"])
    assert tuple(run["source"]["names"])==NAMES


def test_058_population():
    ref = pd.read_csv(ROOT.parent/"kaggle-058/slices.csv").query("seed==47 and trial=='base' and route=='B1'")
    cov = pd.read_csv(ROOT/"coverage.csv").set_index(["cell","label"])
    assert len(cov)==15 and (cov.eligible==cov.extracted).all()
    assert (cov.total==cov.eligible+cov.missing).all()
    assert tuple(cov.loc[(-1,-1),["total","eligible","missing"]])==(10889,10787,102)
    for r in ref.itertuples():
        c = 2*r.https+r.root
        assert cov.loc[(c,1),"total"]==r.tp+r.fn
        assert cov.loc[(c,0),"total"]==r.fp+r.tn
        assert cov.loc[(c,-1),"groups"]==r.groups
        assert cov.loc[(c,0),"groups"]==r.neg_groups


def test_counts_and_denominators():
    df = pd.read_csv(ROOT/"features.csv")
    assert len(df)==15*len(NAMES)
    assert set(df.feature)==set(NAMES)
    assert (df.active<=df.available).all()
    np.testing.assert_allclose(df.active_rate,df.active/df.available)
    table = df.pivot(index=["cell","label"],columns="feature",values="active")
    cov = pd.read_csv(ROOT/"coverage.csv").set_index(["cell","label"]).sort_index()
    assert (table[list(NAMES[:4])].sum(axis=1)==cov.eligible).all()
    assert (table.sensitive_action_external<=table.sensitive_form).all()
    for c in range(4):
        pd.testing.assert_series_equal(table.loc[c,-1],table.loc[c,0]+table.loc[c,1],check_names=False)
    pd.testing.assert_series_equal(table.loc[-1,-1],sum(table.loc[c,-1] for c in range(4)),check_names=False)
    cmp = pd.read_csv(ROOT/"comparison.csv")
    assert (cmp.filter(regex="^zero_").sum(axis=1)==cmp.old_zero).all()
    assert (cmp.legacy_only+cmp.specific_only+cmp.both+cmp.neither==cmp.n).all()
