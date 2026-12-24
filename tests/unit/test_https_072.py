from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd

from phisingml.training.audit_072 import controls72, strata72
from phisingml.training.stage_072 import build


def test_controls_exclude_miss_groups():
    m = np.array([True,False,False,False,False,False])
    groups = np.array([3,3,4,5,3,6])
    labels = np.array([1,1,1,1,0,0])
    times = np.array([5,0,0,1,0,0])
    sets = controls72(m,groups,np.ones(6,bool),labels,times)
    assert [np.flatnonzero(s).tolist() for s in sets]==[[0],[2],[5]]
    x = np.zeros((6,62))
    x[:,3] = [15,16,48,15,15,15]
    x[3,5],x[4,4],x[5,28] = 2,1,65536
    assert strata72(x,x).tolist()==[0,12,24,6,3,2]


def test_stage_072(tmp_path):
    job = tmp_path/"job"
    build(job)
    meta = json.loads((job/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    code = (job/"audit.py").read_text()
    assert code.count("audit72(y,merged,a,abc,full,decisions,gaps)")==1
    assert code.index("audit72(y,merged")>code.index("        gaps.append(gap)")
    assert 'assert pos.sum()==1585 and times[pos].sum()==2192' in code


def test_072_replay(tmp_path):
    root = Path("reports/kaggle-072")
    hashes = json.loads((root/"sha256.json").read_bytes())
    build(tmp_path/"job")
    code = (tmp_path/"job/audit.py").read_text().replace("\n","\r\n")
    assert hashlib.sha256(code.encode()).hexdigest()==hashes["script"]
    for name,wanted in hashes["files"].items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==wanted
    for name in ("splits.csv","folds.csv","history.csv"):
        assert (root/name).read_bytes()==(root.parent/"kaggle-071"/name).read_bytes()


    old,new = [pd.read_csv(root.parent/f"kaggle-{n}/metrics.csv") for n in ("071","072")]
    scores = ["brier","ece"]
    pd.testing.assert_frame_equal(old.drop(columns=scores),new.drop(columns=scores),check_exact=True)
    np.testing.assert_allclose(old[scores],new[scores],rtol=0,atol=1e-12,equal_nan=True)
    before,after = [pd.read_csv(root.parent/f"kaggle-{n}/fits.csv").drop(columns="seconds") for n in ("071","072")]
    pd.testing.assert_frame_equal(before,after,check_exact=True)


def test_072_frequency_and_support():
    root = Path("reports/kaggle-072")
    f = pd.read_csv(root/"frequency.csv")
    e = pd.read_csv(root/"errors.csv")
    m = pd.read_csv(root/"metrics.csv").query("route=='W50' and subset=='https_path'")
    assert f.rows.sum()==1585 and (f.rows*f.misses).sum()==2192
    assert f.full_misses.sum()==m.query("level=='full'").fn.sum()
    assert e.query("subset=='all'").fn.tolist()==m.query("level=='50000'").fn.tolist()
    assert (e.fn==e.fallback+e.both_miss+e.b1_only_hit+e.b3_only_hit+e.both_hit).all()
    assert (e.query("subset=='persistent'").fn==f.rows.iloc[-1]).all()
    support = pd.read_csv(root/"support.csv")
    signals = pd.read_csv(root/"signals.csv")
    assert signals.groupby(["cohort","method"]).feature.nunique().eq(94).all()
    assert np.isfinite(signals[["miss","hit","legit"]]).all().all()
    assert support.query("arm=='miss' and method=='raw' and cohort=='persistent'").n.item()==f.rows.iloc[-1]-f.missing_html.iloc[-1]
