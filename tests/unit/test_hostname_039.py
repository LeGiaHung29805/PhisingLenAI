import json
import runpy

import numpy as np
import pandas as pd

from phisinglenai.features.web import url_features
from phisingml.datasets.host_039 import COLS, channels
from phisingml.training.stage_039 import build


def test_host_invariance():
    urls = ["https://user@BÜCHER.Example.:8443/foo?x=4", "http://xn--bcher-kva.example/"]
    num = np.array([url_features(u) for u in urls])[:,COLS]
    assert np.array_equal(num[0],num[1])
    x = channels(urls)[:,:2**20]
    assert x.nnz and (x[0]!=x[1]).nnz==0


def test_group_quarantine(tmp_path):
    folder = tmp_path/"job"
    build(folder)
    meta = json.loads((folder/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    assert len(meta["dataset_sources"])==7
    assert not any("confirm" in v or "test" in v for v in meta["dataset_sources"])
    job = runpy.run_path(str(folder/"audit.py"))
    assert job["HOST"]["columns"]==COLS
    frame = pd.DataFrame(dict(key=list("aabccdeff"),group=list("111234455"),
                              label=[0,1,0,0,0,1,1,0,0],hit=[False]*5+[True,False,False,False]))
    assert job["quarantine"](frame).blocked.tolist()==[True]*7+[False]*2


def test_audit_evidence():
    from pathlib import Path
    from phisinglenai.features.schema import NAMES
    root = Path("reports/kaggle-039")
    audit = json.loads((root/"overlap.json").read_bytes())
    assert audit["manifest"]==json.loads(Path("reports/host-039.json").read_bytes())
    log = json.loads((root/"log.json").read_bytes())
    assert any("VN aligned 7452" in msg["data"] for msg in log)
    assert any("MAPPED 89827" in msg["data"] for msg in log)
    assert len(audit["outputs"])==4
    stats = pd.read_csv(root/"summary.csv").set_index(["source","part"])
    profiles = pd.read_csv(root/"features.csv")
    for (source,part),row in stats.iterrows():
        p = profiles[(profiles.source==source)&(profiles.part==part)]
        assert p.feature.tolist()==[NAMES[i] for i in COLS]
        assert (p.finite==row.rows).all() and row.nnz>=row.rows
        if part=="candidate":
            original = stats.loc[(source,"train")]
            assert original.rows-original.blocked==row.rows
            assert row.mixed_rows==row.multi_rows==row.blocked==0
    assert stats.loc[("vn","train")].blocked==audit["overlap_rows"]==183
    assert audit["overlap_domains"]==176
