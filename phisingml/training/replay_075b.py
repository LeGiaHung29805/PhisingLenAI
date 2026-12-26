"""Rebuild 073 only on its original training inputs. No external evaluation data."""
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from .stage_073 import build as previous


def build(out):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        previous(base)
        code = (base/"content.py").read_text()
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    ref = json.loads(Path("reports/kaggle-073/sha256.json").read_bytes())
    assert hashlib.sha256(code.replace("\n","\r\n").encode()).hexdigest()==ref["script"]
    changes = {
        "    raw = margins((keep,tf,scaler,svm,trees),text,a)":"""    joblib.dump((keep,tf,scaler,svm,trees),"base075.joblib",compress=2)
    raw = margins((keep,tf,scaler,svm,trees),text,a)""",
        "    return z,dict(cb_iter=":"    LAST[:] = [cb,lr]\n    return z,dict(cb_iter=",
        "                history.append(dict(seed=seed,fold=k,arm=arm,features=":"""                if arm in ("pilot","combined"):
                    frozen.append((seed,k,arm,cuts,model,*LAST))
                history.append(dict(seed=seed,fold=k,arm=arm,features=""",
        '    cfg.update(seconds=time.monotonic()-start)':'''    assert len(frozen)==50
    for name,sha in REPLAY.items():
        assert digest(Path(name))==sha,name
    joblib.dump(frozen,"folds075.joblib",compress=2)
    pins = {name:digest(Path(name)) for name in ["base075.joblib","folds075.joblib"]}
    Path("pins075.json").write_text(json.dumps(pins))
    print("FROZEN",pins,flush=True)
    cfg.update(seconds=time.monotonic()-start)'''}
    for old,new in changes.items():
        assert code.count(old)==1,old
        code = code.replace(old,new)
    replay = {k:ref["files"][k] for k in ["splits.csv","folds.csv","content_folds.csv","frequency.csv"]}
    code = "import joblib\nLAST=[]\nfrozen=[]\nREPLAY="+repr(replay)+"\n"+code
    compile(code,"freeze.py","exec")
    meta.update(id="thomastedison/phisinglenai-replay-075b",title="PhisingLenAI Replay 075B",code_file="freeze.py")
    out.mkdir()
    (out/"freeze.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
