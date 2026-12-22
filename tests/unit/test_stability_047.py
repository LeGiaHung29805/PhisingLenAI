import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.training.stability_047 import SEEDS, decisions, splits_for
from phisingml.training.stage_047 import build

ROOT = Path("reports/kaggle-047")


def test_seeds_hold_out_whole_groups():
    g = np.repeat(np.arange(201),np.arange(201)%4+1)
    signatures = set()
    for seed in SEEDS:
        parts = list(splits_for(g,seed))
        assert len(parts)==5
        np.testing.assert_array_equal(np.sort(np.concatenate([x[-1] for x in parts])),np.arange(len(g)))
        signatures.add(tuple(parts[0][-1]))
        for _,*blocks in parts:
            assert sum(len(np.unique(g[x])) for x in blocks)==201
    assert len(signatures)==6


def test_strict_integer_boundary_with_missing_html():
    # 200 negatives allow 2 or 3 FP, one already spent on the fallback.
    y = np.r_[np.zeros(200),1,1,1]
    z = np.zeros((205,2))
    z[[0,1,2,3,200,201,202,203,204],:] = np.array([.99,.9,.8,.7,.95,.85,.75,.8,.86])[:,None]
    full = np.ones(len(z),bool)
    full[[0,203,204]] = False
    z[~full,1] = np.nan
    for b,allowed in [(15,2),(20,3)]:
        rows = list(decisions(y,full,z,b))
        assert len(rows)==3
        for _,_,v,p in rows:
            assert np.isfinite(v).all()
            assert p[:200].sum()==allowed
            np.testing.assert_array_equal(p[~full],rows[0][-1][~full])


def test_private_script_and_files(tmp_path):
    out = tmp_path/"job"
    build(out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["kernel_sources"]
    code = (out/"stability.py").read_text()
    assert "hold011" not in code and "pilot_validation(" not in code
    sha = json.loads((ROOT/"sha256.json").read_bytes())
    assert hashlib.sha256(code.replace("\n","\r\n").encode()).hexdigest()==sha["script"]
    for name,value in sha["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value
    assert any("DONE" in r["data"] for r in json.loads((ROOT/"kaggle-log.json").read_bytes()))
    history = pd.read_csv(ROOT/"history.csv")
    assert len(history)==30 and (history.cb_iter==180).all() and (history.trees==400).all()


def test_replay_and_counts():
    rows = pd.read_csv(ROOT/"folds.csv")
    old = pd.read_csv(ROOT.parent/"kaggle-046/folds.csv")
    cols = ["tp","fp","tn","fn"]
    ix = ["fold","part","route"]
    ref = old[old.route.isin(["B1","W25","W50"])].set_index(ix).sort_index()
    replay = rows.query("seed==0 and budget==20").set_index(ix).sort_index()
    pd.testing.assert_frame_equal(replay[cols+["threshold"]],ref[cols+["threshold"]],atol=1e-10,rtol=0)
    split = pd.read_csv(ROOT/"splits.csv")
    assert split.query("role=='held'").sha256.nunique()==30
    assert (split.groupby(["seed","fold"])["groups"].sum()==9169).all()
    tune = rows.query("part=='tune'")
    assert len(tune)==180 and (1000*tune.fp < tune.budget*(tune.fp+tune.tn)).all()
    key = ["seed","route","budget"]
    held = rows.query("part=='held'").groupby(key)
    metrics = pd.read_csv(ROOT/"metrics.csv")
    allrows,html,missing = [metrics[metrics.part==p].set_index(key).sort_index() for p in ("all","html","missing")]
    assert len(allrows)==36 and (allrows.n==10889).all()
    pd.testing.assert_frame_equal(held[cols].sum(),allrows[cols])
    pd.testing.assert_frame_equal(html[cols]+missing[cols],allrows[cols])
    np.testing.assert_array_equal(held.missing_fp.sum(),missing.fp)
    assert (missing.groupby(level=["seed","budget"])[cols].nunique()==1).all().all()


def test_summary_excludes_replay():
    from phisingml.training.report_047 import summarize

    summary,paired = summarize(ROOT)
    assert len(summary)==6 and len(paired)==15
    assert set(paired.seed)==set(SEEDS[1:])
    pd.testing.assert_frame_equal(summary,pd.read_csv(ROOT/"summary.csv"))
    pd.testing.assert_frame_equal(paired,pd.read_csv(ROOT/"paired.csv"))
