"""Build against the frozen 040 job. Preserve the original unweighted fit calls."""
import json
from pathlib import Path
import sys

from phisingml.training import stage_040


def build(out):
    stage_040.build(out)
    path = out/"audit.py"
    code = path.read_text()
    split = json.loads(Path("reports/kaggle-040/hyperparameters.json").read_bytes())["split_hash"]
    helpers = Path("phisingml/training/weights_041.py").read_text()
    edits = [
        ("def fit(x,",f'EXPECTED = "{split}"\n'+helpers+'\ndef fit(x,'),
        ('    svm = LinearSVC', '''    params,weight_info = source_weights(src[train],tag["mode"])
    print("WEIGHT",tag,weight_info,flush=True)
    svm = LinearSVC'''),
        ('fit(transform(train),y[train])','fit(transform(train),y[train],**params)'),
        ('fit(a[train],y[train])','fit(a[train],y[train],**params)'),
        ('    p = model.predict_proba(margins(valid))[:,1]', '''    raw = margins(valid)
    p = model.predict_proba(raw)[:,1]'''),
        ('info = dict(**tag,train=', 'info = dict(**tag,**weight_info,train='),
        ('    return p,info','    return p,info,raw'),
        ('run="040",spec="8fa1008"', 'run="041",spec="b3e8279",weights="natural or N/(2*n_source) for SVM and ET only"'),
        ('    print("VERIFIED"', '    assert cfg["split_hash"]==EXPECTED\n    print("VERIFIED"'),
        ('    rows,history,splits,hard = [],[],[],[]','    rows,history,splits,profiles,changes = [],[],[],[],[]'),
        ('for mode in ("ph","vn","both"):', 'for mode in ("natural","balanced"):'),
        ('eligible = ~blocked & ((src==mode)|(mode=="both"))','eligible = ~blocked'),
        ('p,info = fit(', 'p,info,raw = fit('),
        ('            splits.append(info)', '''            splits.append(info)
            profiles.extend(describe(tag,src[valid],y[valid],raw,p))'''),
        ('        print("POOLED"', '''        if mode=="natural":
            base = decisions.copy()
        else:
            changes.extend(paired(src,y,base,decisions,blocked))
        print("POOLED"'''),
        ('("splits",splits)]','("splits",splits),("profiles",profiles),("changes",changes)]'),
    ]
    for old,new in edits:
        assert code.count(old)==1,old
        code = code.replace(old,new)
    compile(code,"audit.py","exec")
    path.write_text(code)
    path = out/"kernel-metadata.json"
    meta = json.loads(path.read_bytes())
    meta.update(id="thomastedison/phisinglenai-weights-041",title="PhisingLenAI Weights 041")
    path.write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
