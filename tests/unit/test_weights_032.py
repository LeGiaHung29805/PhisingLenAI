import builtins
import json
from pathlib import Path
import runpy
import symtable

import numpy as np
import pytest

from phisingml.training.stage_032 import build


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


def test_sample_weights(job):
    from phisingml.training.b1_020 import encode
    _,a = encode(["https://example.org","http://example.org/ab",
                  "https://example.org/a/b?x=1","https://example.org/?x=2"])
    y = np.array([1,0,1,1])
    before = a.copy()
    assert job["FACTORS"]=={"FULL":3,"UNIFORM":1}
    assert np.allclose(job["fit_weights"]("FULL",y,a),np.array([1,1,3,1])/1.5)
    assert np.array_equal(job["fit_weights"]("UNIFORM",y,a),np.ones(4))
    assert np.array_equal(a,before)


ROOT = Path("reports/kaggle-032")


def test_replay_and_weights(job):
    import pandas as pd

    cfg = json.loads((ROOT/"hyperparameters.json").read_bytes())
    assert cfg["run"]=="032" and cfg["variants"]==job["FACTORS"]
    assert cfg["baseline_sha"]==job["CFG"]["bundle_sha256"]
    assert cfg["b3"]==job["CFG"]["b3"]
    previous = ROOT.with_name("kaggle-031")
    for file in ("FULL_metrics.csv","replay.csv"):
        pd.testing.assert_frame_equal(pd.read_csv(ROOT/file),pd.read_csv(previous/file),
                                      rtol=0,atol=1e-10)
    for variant in job["FACTORS"]:
        splits = pd.read_csv(ROOT/f"{variant}_splits.csv")
        pd.testing.assert_frame_equal(splits,pd.read_csv(previous/"FULL_splits.csv"))
        history = pd.read_csv(ROOT/f"{variant}_history.csv")
        threshold = history.query("part == 'threshold'")
        assert len(history)==60 and len(threshold)==20
        assert (threshold.fp<=threshold.budget).all()
        for row in splits.query("part == 'fit'").itertuples():
            weight = cfg["weights"][variant][str(row.fold)]
            assert weight["n"]==row.n
            if variant=="FULL":
                assert weight["sha256"]==job["EXPECTED_WEIGHTS"][str(row.fold)]
                assert 0<weight["above_one"]<row.positive
                assert np.isclose(weight["maximum"]/weight["minimum"],3)
            else:
                assert weight["minimum"]==weight["maximum"]==1


def test_paired_counts():
    import pandas as pd

    df = pd.read_csv(ROOT/"slices.csv",dtype={"model":str})
    assert len(df)==600
    keys = ["positive","negative","tp","fp","rescued","lost","added_fp","removed_fp"]
    grouped = df.set_index(["variant","model","fold","group"])[keys]
    assert grouped.index.is_unique
    for (variant,model,fold),part in df.groupby(["variant","model","fold"]):
        counts = part.set_index("group")[keys]
        for groups in (["root","other"],["root","short","medium","long"],
                       ["http_all","https_all"],["query","no_query"]):
            assert counts.loc[groups].sum().equals(counts.loc["all"])
        control = grouped.loc["FULL",model,fold,"all"]
        obs = counts.loc["all"]
        assert obs.tp-control.tp==obs.rescued-obs.lost
        assert obs.fp-control.fp==obs.added_fp-obs.removed_fp
    pooled = pd.read_csv(ROOT/"pooled.csv",dtype={"model":str})
    assert len(pooled)==4
    for row in pooled.itertuples():
        total = grouped.xs((row.variant,row.model,"all"),level=("variant","model","group")).sum()
        assert (row.tp,row.fp,row.n)==(total.tp,total.fp,89827)
        assert row.tp+row.fn==total.positive==22707
        assert row.fp+row.tn==total.negative==67120
