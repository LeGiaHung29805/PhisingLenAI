import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.datasets.prepare_065 import skeleton, web
from phisingml.training.templates_065 import combined_groups, duplicates65
from phisingml.training.stage_065 import build

ROOT = Path("reports/kaggle-065")
OLD = ROOT.parent/"kaggle-064"


def test_tree_definition():
    def shape(html):
        return skeleton(web.LexborHTMLParser(html))
    assert shape("<p id='x'>hi</p><div></div>")==shape("<p>other</p><div></div>")
    assert shape("<div><span></span></div>")!=shape("<div></div><span></span>")
    assert shape("<p></p><div></div>")!=shape("<div></div><p></p>")


def test_transitive():
    g = np.array([1,1,2,2,3,4,5,6])
    full = np.array([1,1,1,1,1,0,1,1],bool)
    ids = np.array([1,2,2,3,3,-6,-7])
    result = combined_groups(g,full,ids)
    assert len(set(result[:5]))==1 and len(set(result))==4
    y = np.array([1,1,1,1,0,0,0])
    d = duplicates65(ids,g[full],y,y==1)
    assert d["miss_clusters"]==3 and d["miss_with_peer"]==2
    assert d["miss_other_group"]==3 and d["miss_mixed"]==1 and d["miss_redundant"]==1


def test_job(tmp_path):
    out = tmp_path/"job"
    build(out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    code = (out/"templates.py").read_text()
    assert 'filters=[("split","=","train")]' in code and "def decisions(" not in code
    assert "hold011" not in code and "pilot_validation(" not in code
    sha = json.loads((ROOT/"sha256.json").read_bytes())
    assert hashlib.sha256(code.replace("\n","\r\n").encode()).hexdigest()==sha["script"]
    for name,expected in sha["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected
    assert json.loads((ROOT/"hyperparameters.json").read_bytes())["partitions"]==json.loads(
        (ROOT/"templates065.json").read_bytes())


def test_replay_and_matching():
    for name in ("metrics","splits","contrasts","cohort_profile","repeated"):
        pd.testing.assert_frame_equal(pd.read_csv(ROOT/(name+".csv")),pd.read_csv(OLD/(name+".csv")),
                                      atol=1e-10,rtol=0)
    q = pd.read_csv(ROOT/"query.csv")
    assert len(q)==60
    assert q[q.no_query]["query"].eq(0).all()
    assert q[(q.cohort=="miss")&q.exclude_top].before.eq(224).all()
    for _,x in q.groupby(["scale","exclude_top","no_query"]):
        assert x.strata.nunique()==1 and len(x)==3
        np.testing.assert_allclose(x.mass,x.mass.iloc[0])
    ref = pd.read_csv(OLD/"contrasts.csv").set_index(["mode","cohort"])
    for r in q[~q.no_query&~q.exclude_top&q.scale.isin(["rows","groups"])].itertuples():
        for key in ("n","query","urgency","shap_url","shap_html","phi_query_length"):
            assert abs(getattr(r,key)-ref.loc[(r.scale,r.cohort),key])<1e-10


def test_grouped():
    dup = pd.read_csv(ROOT/"duplicates.csv").set_index("kind")
    assert (dup.miss_clusters+dup.miss_redundant==327).all()
    overlap = pd.read_csv(ROOT/"overlap.csv")
    assert len(overlap)==100
    assert overlap.groupby(["kind","seed"]).misses.sum().eq(327).all()
    assert overlap.groupby(["kind","seed"]).n.sum().eq(10787).all()
    assert (overlap.miss_shared<=overlap.shared).all()
    if dup.loc["dom","cross_clusters"]==0:
        assert not (ROOT/"grouped_metrics.csv").exists()
        return
    f = pd.read_csv(ROOT/"grouped_folds.csv",converters={"threshold":float})
    old = pd.read_csv(OLD/"folds.csv",converters={"threshold":float}).query("trial=='base'")
    k = ["seed","fold","route","part"]
    pd.testing.assert_series_equal(f.set_index(k).threshold.sort_index(),old.set_index(k).threshold.sort_index())
    m = pd.read_csv(ROOT/"grouped_metrics.csv").set_index(["seed","route"]).sort_index()
    cols = ["tp","fp","tn","fn"]
    pd.testing.assert_frame_equal(f.query("part=='held'").groupby(["seed","route"])[cols].sum(),m[cols])
    assert len(m)==20 and m.old_common.between(0,327).all()
    hist = pd.read_csv(ROOT/"grouped_history.csv")
    assert len(hist)==25 and hist.cb_iter.eq(180).all()
