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
