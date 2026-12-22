import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.feature_extraction import FeatureHasher
from sklearn.feature_extraction.text import HashingVectorizer

from phisingml.datasets.suffix_044 import touching
from phisingml.training.audit_044 import support044
from phisingml.training.stage_044 import build

ROOT = Path("reports/kaggle-044")
OLD = Path("reports/kaggle-043")


def test_tail_counts_include_boundary_but_not_path_or_ip():
    for combined,width in [(True,21),(False,20)]:
        vec = HashingVectorizer(analyzer="char",ngram_range=(2,5),n_features=2**width,
                                norm=None,alternate_sign=False,dtype=np.float32)
        hasher = FeatureHasher(n_features=2**width,input_type="string",alternate_sign=False,dtype=np.float32)
        host,path = "a.shop.com.vn","/TEST.vn"
        rest = " "+path if combined else ""
        full = vec.transform([host+rest])
        removed = hasher.transform([touching(host,path,False,combined)])
        expected = vec.transform(["a.shop.com"])+vec.transform([rest])
        assert (full-removed!=expected).nnz==0
    assert touching("127.0.0.1","/",True,True)==[]
    assert touching("localhost","/",False,False)==[]


def test_unique_group_support():
    x = csr_matrix([[3,0,0],[1,2,0],[1,0,0]])
    assert support044(x,np.array([7,7,12])).tolist()==[2,1,0]


def test_private_stage(tmp_path):
    out = tmp_path/"job"
    build(out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    assert meta["dataset_sources"][-1].endswith("suffix-044")
    code = (out/"train.py").read_text()
    assert 'support044(new[fit,:2**20],g[fit])' in code
    assert 'FACTORS = {"FULL":3}' in code


def test_verified_replay():
    manifest = json.loads((ROOT/"sha256.json").read_bytes())
    for name,sha in manifest["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==sha
    current,old = [json.loads((p/"hyperparameters.json").read_bytes()) for p in (ROOT,OLD)]
    assert current["run"]=="044" and current["weights"]==old["weights"]
    assert current["suffix"]==json.loads(Path("reports/suffix-044.json").read_bytes())
    for name in ["FULL_splits","FULL_metrics","FULL_changes","replay","signals","attribution"]:
        a,b = [pd.read_csv(p/(name+".csv")) for p in (ROOT,OLD)]
        pd.testing.assert_frame_equal(a,b,rtol=0,atol=1e-10)
    log = json.loads((ROOT/"kaggle-log.json").read_bytes())
    assert any("TAIL VERIFIED 89827" in row["data"] for row in log)


def test_effects_and_decomposition():
    x = pd.read_csv(ROOT/"impact.csv",dtype={"model":str})
    cols = ["tp","fp","tn","fn"]
    assert len(x)==5*10*11
    for _,d in x.groupby(["fold","model","subset"]):
        b = d[d.variant=="base"].iloc[0]
        assert (d.tp-b.tp==d.rescued-d.lost).all()
        assert (d.fp-b.fp==d.added_fp-d.removed_fp).all()
        assert (d.tp+d.fn==b.tp+b.fn).all() and (d.fp+d.tn==b.fp+b.tn).all()
    for _,d in x.groupby(["model","variant"]):
        tab = d.groupby("subset")[cols].sum()
        assert tab.loc["all"].sum()==89827
        for parts in [["risk","unflagged"],["https_root","https_other","http_root","http_other"],
                      ["no_tail","unseen","few","frequent"]]:
            assert (tab.loc["all"]==tab.loc[parts].sum()).all()
    c = pd.read_csv(ROOT/"contrast.csv").groupby("fold").delta.sum()
    a = pd.read_csv(OLD/"attribution.csv")
    assert np.allclose(c,a[a.feature=="host_grams"].sort_values("fold").delta)
    support = pd.read_csv(ROOT/"support.csv")
    assert len(support)==100 and (support[support.band=="unseen"].absolute==0).all()
