import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.training.report_078 import summarize
from phisingml.training.stage_078 import build,perturb78


ROOT = Path("reports/kaggle-078")
OLD = Path("reports/kaggle-077")


def test_nested_noise_training_only():
    a = np.zeros((77243,28),dtype=np.float32)
    a[::2,21] = 1
    orig = a.copy()
    ids = np.array([],dtype=int)
    for rate in (0,.05,.15):
        z,ix = perturb78(a,rate)
        assert np.array_equal(orig,a) and not np.shares_memory(z,a)
        assert len(ix)==round(rate*len(a)) and np.array_equal(ix[:len(ids)],ids)
        assert np.count_nonzero(a!=z)==len(ix)
        np.testing.assert_array_equal(z[ix,21],1-a[ix,21])
        ids = ix


def test_pinned_script_and_sources(tmp_path):
    build(tmp_path)
    m = json.loads((tmp_path/"kernel-metadata.json").read_bytes())
    assert m["is_private"] and not m["enable_internet"]
    assert m["kernel_sources"]==["thomastedison/phisinglenai-replay-075b"]
    assert not any("comp" in name or "external" in name for name in m["dataset_sources"])
    pins = json.loads((ROOT/"sha256.json").read_bytes())
    src = (tmp_path/"train.py").read_bytes()
    assert hashlib.sha256(src).hexdigest()==pins["script_lf"]
    assert b"numbers,ids = perturb78(X,rate)" in src and b"raw = margins(bundle,text,a)" in src
    for file,sha in pins["files"].items():
        assert hashlib.sha256((ROOT/file).read_bytes()).hexdigest()==sha


def test_training_and_replay():
    fits = pd.read_csv(ROOT/"history.csv",keep_default_na=False).set_index("arm")
    assert fits.sha256.nunique()==3 and (fits.trees==400).all() and (fits.svm_iter<5000).all()
    for arm,rate in [("ROOT",0),("P05",.05),("P15",.15)]:
        _,ids = perturb78(np.zeros((77243,28),dtype=np.float32),rate)
        assert fits.loc[arm,"changed"]==len(ids)
        assert fits.loc[arm,"ids_sha"]==hashlib.sha256(ids.astype("<i8").tobytes()).hexdigest()
    cal = pd.read_csv(ROOT/"calibration.csv")
    assert len(cal)==75 and not cal.duplicated(["seed","fold","arm"]).any()
    assert cal.iterations.between(1,1999).all()
    keys = ["route","seed","fold"]
    df = pd.read_csv(ROOT/"folds.csv")
    ref = pd.read_csv(OLD/"folds.csv").query("arm=='ROOT'").set_index(keys).sort_index()
    assert len(df)==150 and set(df.arm)==set(fits.index)
    for arm,rows in df.groupby("arm"):
        cols = ["threshold","n"]+(["tp","fp","tn","fn"] if arm=="ROOT" else [])
        pd.testing.assert_frame_equal(rows.set_index(keys)[cols].sort_index(),ref[cols],check_exact=True)


def test_paired_counts_and_registered_gate():
    d = pd.read_csv(ROOT/"metrics.csv")
    keys = ["route","seed","subset"]
    assert len(d)==330 and (d.n==d.tp+d.fp+d.tn+d.fn).all()
    assert (d.query("subset=='html'").n==10787).all()
    np.testing.assert_allclose(d.recall,d.tp/(d.tp+d.fn))
    np.testing.assert_allclose(d.fpr,d.fp/(d.fp+d.tn))
    ref = pd.read_csv(OLD/"metrics.csv").query("arm=='ROOT'").set_index(keys)
    for _,rows in d.groupby("arm"):
        s = rows.set_index(keys).reindex(ref.index)
        assert (s.fp-ref.fp==s.fp_new-s.fp_fixed).all()
        assert (s.tp-ref.tp==s.tp_new-s.tp_lost).all()
    result = summarize(d)
    pd.testing.assert_frame_equal(result,pd.read_csv(ROOT/"summary.csv"))
    for _,rows in result.groupby("route"):
        base = rows.query("arm=='ROOT'").iloc[0]
        for x in rows.itertuples():
            assert x.improves==bool(x.recall>=base.recall and x.recall>=.8 and x.fpr<.02 and x.fpr<=base.fpr
                                    and x.https_root_fpr<=base.https_root_fpr
                                    and x.https_path_recall>=base.https_path_recall
                                    and x.flip_rate<base.flip_rate and x.mean_abs_shift<base.mean_abs_shift)
