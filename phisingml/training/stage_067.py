"""Reuse the locked grouping, estimators and fixed-cut evaluation from 066."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_shift_066 import build as previous


def build(out):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        previous(base)
        code = (base/"shift.py").read_text()
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    helpers = Path(__file__).with_name("balance_067.py").read_text()
    replacements = {
        "def allowed66(":helpers+"\n\ndef allowed66(",
        'spec="686d3b1"':'spec="c761279",balance="sqrt class frequency ratio, clip [0.5,2], preserve class mass",modes=["base","lang","url","joint","english","matched"]',
        "abc, k, history):":"abc, k, history, language, cell, mode):",
        "    keep, tf, scaler, x = prepare(text[train], a[train])":"""    w = balance67(y[train],language[train],cell[train],mode,w)
    keep, tf, scaler, x = prepare(text[train], a[train])""",
        "    cb = catboost.CatBoostClassifier(**CB).fit(abc[tr], y[tr])":"""    wh = balance67(y[tr],language[tr],cell[tr],mode,None)
    cb = catboost.CatBoostClassifier(**CB).fit(abc[tr], y[tr], sample_weight=wh)""",
        "    cohorts = dict(pilot=all_rows,future=future,non_en=other)":"""    language = np.where(unknown,-1,other.astype(int))
    cell = 2*(a[:,21]==1).astype(int)+(a[:,3]==1)
    slices.update({name:cell==i for i,name in enumerate(("http_path","http_root","https_path","https_root"))})
    slices.update(unknown=unknown,en=language==0)
    cohorts = dict(pilot=all_rows,future=future,non_en=other)""",
        "        for mode,exclude in dict(base=~all_rows,future=future,non_en=other|unknown).items():":"""        for mode in cfg["modes"]:
            exclude = other|unknown if mode in ("english","matched") else ~all_rows""",
        "                for role,ix in zip":"""                swaps = dict(learn=0,cal=0,tune=0,held=0)
                if mode=="matched":
                    tr,swaps["learn"] = match67(learn,merged,y,full,keep,100*seed+2*k)
                    ca,swaps["cal"] = match67(cal,merged,y,full,keep,100*seed+2*k+1)
                for role,ix in zip""",
        "role=role,n=len(ix),positive=":"role=role,n=len(ix),swapped=swaps[role],other=int(other[ix].sum()),missing=int(unknown[ix].sum()),positive=",
        "fit_pair(tr,ca,target,4,y,full,text,a,abc,k,history)":"fit_pair(tr,ca,target,4,y,full,text,a,abc,k,history,language,cell,mode)",
    }
    for old,new in replacements.items():
        assert code.count(old)==1,old
        code = code.replace(old,new)
    assert code.count('if mode not in ("base",cohort):')==2
    code = code.replace('if mode not in ("base",cohort):','if mode in ("english","matched") and cohort!="non_en":')
    compile(code,"balance.py","exec")
    meta.update(id="thomastedison/phisinglenai-language-url-067",
                title="PhisingLenAI Language URL 067",code_file="balance.py")
    out.mkdir()
    (out/"balance.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
