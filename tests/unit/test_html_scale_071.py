from pathlib import Path
import json

import numpy as np
import pandas as pd
import pytest

from phisingml.datasets.html_071 import isolate71
from phisingml.training.html_scale_071 import sizes71
from phisingml.training.stage_071 import build


def test_drop_transitive_template_and_missing_groups():
    frame = pd.DataFrame({"order":range(11),"group":[1,1,2,2,3,4,4,5,6,7,8]})
    ix = np.array([0,1,2,3,4,5,7,8,9,10])
    ids = np.array(["banned","a","a","b","b","c","c","","",""])
    keep,groups,overlap,partial = isolate71(frame,ix,ids,["banned"])
    assert ix[keep].tolist()==[8,9,10]
    assert len(set(groups[keep]))==3
    assert overlap.sum()==5 and partial.sum()==2


def test_keep_whole_groups_in_fixed_order():
    frame = pd.DataFrame({"order":range(5),"group":[1,2,3,4,5]})
    ix = np.arange(5)
    ids = np.array(["a","b","a","b",""])
    keep,g,_,_ = isolate71(frame,ix,ids,["unseen"])
    assert keep.tolist()==[0,2,1,3,4]
    assert sizes71(g[keep])=={5:"full"}
    assert sizes71(np.repeat(np.arange(20000),3))=={10002:"10000",30000:"30000",50001:"50000",60000:"full"}
    with pytest.raises(AssertionError):
        sizes71(g)


def test_stage(tmp_path):
    ref = json.loads(Path("reports/scale-011.json").read_bytes())
    manifest = tmp_path/"fixture.json"
    manifest.write_text(json.dumps({k:ref[k] for k in ("revision","extractor")}))
    out = tmp_path/"job"
    build(out,manifest)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    code = (out/meta["code_file"]).read_text()
    assert "hold011" not in code and "def decisions(" not in code
    assert "CatBoostClassifier(**CB).fit(x[:n],y[:n])" in code
    assert "assert len(np.unique(merged))==8321" in code
