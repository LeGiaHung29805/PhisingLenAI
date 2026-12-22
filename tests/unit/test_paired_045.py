import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.training.paired_045 import outcomes, routes
from phisingml.training.stage_045 import build

ROOT = Path("reports/kaggle-045")


def test_truth_table_and_fallback():
    b1 = np.array([0,1,0,1,1,0],bool)
    b3 = np.array([0,0,1,1],bool)
    full = np.array([1,1,1,1,0,0],bool)
    pred = routes(b1,b3,full)
    assert pred["OR"].tolist()==[0,1,1,1,1,0]
    assert pred["AND"].tolist()==[0,0,0,1,1,0]
    for p in pred.values():
        assert np.array_equal(p[~full],b1[~full])
    row = outcomes(np.repeat([1,0],4),np.tile(b1[:4],2),np.tile(b3,2))
    for key in ("rescued","lost","common_fn","both_tp","added_fp","fixed_fp","common_fp","both_tn"):
        assert row[key]==1


def test_private_frozen(tmp_path):
    out = tmp_path/"job"
    build(out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    code = (out/"paired.py").read_text()
    assert ".fit(" not in code and "hold011" not in code and "load_inputs(" not in code
    assert 'b3_score(cb,abc' in code and 'margins(saved["b1"],text,a)' in code
    sha = json.loads((ROOT/"sha256.json").read_bytes())
    for name,value in sha["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value
    script = (out/"paired.py").read_text().replace("\n","\r\n").encode()
    assert hashlib.sha256(script).hexdigest()==sha["script"]
    log = json.loads((ROOT/"kaggle-log.json").read_bytes())
    assert any("DONE" in row["data"] for row in log)


def test_replay_and_paired_counts():
    pilot = pd.read_csv("reports/kaggle-043/replay.csv").query("source=='pilot'").set_index("model")
    scores = pd.read_csv(ROOT/"scores.csv").set_index(["part","model"])
    for key,old in [(("pilot","B1"),"022"),(("html","B3"),"B3")]:
        np.testing.assert_allclose(scores.loc[key],pilot.loc[old,scores.columns].astype(float),atol=1e-10,rtol=0)
    x = pd.read_csv(ROOT/"metrics.csv")
    assert len(x)==8 and (x.tp+x.fp+x.tn+x.fn==x.n).all()
    assert np.allclose(x.recall,x.tp/(x.tp+x.fn)) and np.allclose(x.fpr,x.fp/(x.fp+x.tn))
    assert (x.max_fp*50<x.fp+x.tn).all() and ((x.max_fp+1)*50>=x.fp+x.tn).all()
    cols = ["tp","fp","tn","fn"]
    tab = pd.read_csv(ROOT/"errors.csv").set_index("subset")
    for name in ["https","root","form","risk","cross_form","password","redirect"]:
        assert (tab.loc[name].iloc[:11]+tab.loc["no_"+name].iloc[:11]==tab.loc["all"].iloc[:11]).all()
    a = tab.loc["all"]
    html = x[x.part=="html"].set_index("route")
    assert a.common_fn==html.loc["OR","fn"] and a.common_fp==html.loc["AND","fp"]
    assert a.rescued==html.loc["B1","fn"]-a.common_fn
    assert a.lost==html.loc["B3","fn"]-a.common_fn
    assert a.added_fp==html.loc["B3","fp"]-a.common_fp
    assert a.fixed_fp==html.loc["B1","fp"]-a.common_fp
    for name,row in x[x.part=="pilot"].set_index("route").iterrows():
        np.testing.assert_array_equal(row[cols],html.loc[name.replace("_first",""),cols]+scores.loc[("missing","B1"),cols])
