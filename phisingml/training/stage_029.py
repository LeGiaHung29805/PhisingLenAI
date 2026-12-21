"""Instrument the locked 028 script without changing estimators or decisions."""
import hashlib
import json
from pathlib import Path
import sys
from phisingml.training.stage_028 import build as baseline


def build(out):
    baseline(out)
    path = out/"train.py"
    code = path.read_text()
    root = Path("reports/kaggle-028")
    hashes = json.loads((root/"sha256.json").read_bytes())
    reference = {}
    for name in ("splits","metrics","changes"):
        data = (root/(name+".csv")).read_bytes().replace(b"\r\n",b"\n")
        assert hashlib.sha256(data).hexdigest()==hashes["files"][name+".csv"]
        reference[name] = data.decode()
    def inject(anchor,extra):
        nonlocal code
        assert code.count(anchor)==1
        code = code.replace(anchor,extra+"\n"+anchor)
    inject("def evaluate(",Path("phisingml/training/diagnose_029.py").read_text()+"\nREFERENCE = "+repr(reference)+"\n")
    inject("    seen = np.zeros(len(y),int)", """    gaps = np.full((2,len(y)),np.nan)
    signals = np.full(len(y),-1)
    coverage = np.full(len(y),np.nan)
    folds = np.full(len(y),-1)""")
    inject("        zh = scores(held)", """        component_cuts = [choose(y[tune],v,limits["primary"]) for v in ztune.T]
        log("COMPONENTS",f,component_cuts)""")
    inject("        for i,method in enumerate(METHODS):\n            layer,cuts", """        signals[held] = (zh>=component_cuts) @ np.array([4,2,1])
        xheld = old[held]
        coverage[held] = np.diff(xheld[:,models[0][0]].indptr)/np.diff(xheld.indptr)
        folds[held] = f""")
    inject("                        decisions[k][i,held] = p>=t", """                        if k=="primary":
                            gaps[i,held] = t-p""")
    inject("    import matplotlib.pyplot as plt", """    verify_replay(REFERENCE)
    assert np.isfinite(gaps).all() and np.isfinite(coverage).all()
    assert np.array_equal(gaps<=0,decisions["primary"]) and (folds>=0).all()
    report = summarize(a,y,g,folds,gaps,signals,coverage)
    report.to_csv("diagnosis.csv",index=False)
    log("DIAGNOSIS",report.iloc[0].to_dict())""")
    code = code.replace('run="028"','run="029"')
    compile(code,"train.py","exec")
    path.write_text(code)
    file = out/"kernel-metadata.json"
    meta = json.loads(file.read_bytes())
    meta.update(id="thomastedison/phisinglenai-b1-errors-029",title="PhisingLenAI B1 Errors 029")
    file.write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
