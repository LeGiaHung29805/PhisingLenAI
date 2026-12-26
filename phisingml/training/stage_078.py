"""Generate 078 from the byte-verified 077 training job."""
import ast
import csv
import hashlib
import inspect
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

from .stage_077 import build as previous


def perturb78(x,rate):
    """One nested random ordering of training rows, independent of labels."""
    assert rate in (0,.05,.15) and np.isin(x[:,21],[0,1]).all()
    ids = np.random.default_rng(78).permutation(len(x))[:round(rate*len(x))]
    modified = x.copy()
    modified[ids,21] = 1-modified[ids,21]
    return modified,ids


def build(out):
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)/"prior"
        previous(folder)
        code = (folder/"train.py").read_bytes()
        meta = json.loads((folder/"kernel-metadata.json").read_bytes())
    root = Path("reports/kaggle-077")
    pins = json.loads((root/"sha256.json").read_bytes())
    assert hashlib.sha256(code).hexdigest()==pins["script_lf"]
    assert hashlib.sha256((root/"folds.csv").read_bytes()).hexdigest()==pins["files"]["folds.csv"]
    refs = {(int(r["seed"]),int(r["fold"]),r["route"]):(float(r["threshold"]),int(r["tp"]),int(r["fp"]))
            for r in csv.DictReader((root/"folds.csv").read_text().splitlines()) if r["arm"]=="ROOT"}
    assert len(refs)==50
    code = code.decode()
    first = code.index("ARMS = ")
    last = code.index("def features77")
    code = (code[:first]+inspect.getsource(perturb78)+f"\nREF.update({refs!r})\n"+
            'ARMS = {"ROOT":0,"P05":0.05,"P15":0.15}\n\n'+code[last:])
    code = code[:code.index("        raw = margins(bundle")] + """        raw = margins(bundle,text,a)
        flip = margins(bundle,text,features77(a,False,True))
""" + code[code.index("        history = dict(arm="):]
    changes = {
        'spec="e61f467"':'spec="df7c31b",noise_seed=78,root_negative=2',
        'for arm,(factor,mask) in ARMS.items()':'for arm,rate in ARMS.items()',
        'numbers = features77(X,mask)':'numbers,ids = perturb78(X,rate)',
        'weights77(w,Y,X,factor)':'weights77(w,Y,X,2)',
        '"root",factor,"mask",mask':'"root",2,"rate",rate,"changed",len(ids)',
        'history = dict(arm=arm,':'history = dict(arm=arm,rate=rate,changed=len(ids),ids_sha=hash70(ids),',
        'flip_rate=float(':'mean_abs_shift=float(np.abs(p[m]-f[m]).mean()),flip_rate=float(',
        '077.joblib':'078.joblib',
        'config077.json':'config078.json',
    }
    for old,new in changes.items():
        assert code.count(old)==1,old
        code = code.replace(old,new)
    assert code.count('arm=="BASE"')==2
    code = code.replace('arm=="BASE"','arm=="ROOT"')
    ast.parse(code)
    meta.update(id="thomastedison/phisinglenai-partial-https-078",title="PhisingLenAI Partial HTTPS 078")
    out.mkdir(exist_ok=True)
    (out/"train.py").write_bytes(code.encode())
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
