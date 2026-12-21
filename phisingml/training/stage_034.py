"""Stage paired 034 fits with a separate numeric view for LinearSVC."""
import json
from pathlib import Path
import sys

from phisingml.training.stage_032 import build as stage_weights


def build(out):
    stage_weights(out)
    path = out/"train.py"
    code = path.read_text()
    code = code[:code.index("FACTORS = {")] + '''
FACTORS = {"FULL":3, "SVM_MASK":3}


def svm_view(raw,variant):
    if variant=="FULL":
        return raw
    assert variant=="SVM_MASK"
    view = raw.copy()
    view[:,21] = 0
    return view


''' + code[code.index("def proxies"):]
    changes = [
        ('run="032"', 'run="034",svm_mask_column=21'),
        ('    if variant=="FULL":\n        assert checksum==EXPECTED_WEIGHTS[str(f)]\n    else:\n        assert np.all(w==1)',
         '    assert checksum==EXPECTED_WEIGHTS[str(f)]'),
        ('w = fit_weights(variant,y[fit],raw[fit])','w = trial_weights("B",y[fit],raw[fit])'),
        ('        a = raw\n','        a = svm_view(raw,variant)\n'),
        ('fit(a[fit],y[fit],sample_weight=w)','fit(raw[fit],y[fit],sample_weight=w)'),
        ('def margins(bundle,counts,num):','def margins(bundle,counts,num,tree_num=None):'),
        ('trees.predict_proba(num)', 'trees.predict_proba(num if tree_num is None else tree_num)'),
        ('def triple(models,inputs,a):','def triple(models,inputs,a,tree_num=None):'),
        ('margins(old,x,a)','margins(old,x,a,tree_num)'),
        ('margins(new,hp,a)','margins(new,hp,a,tree_num)'),
        ('    store = dict(control={},weights={},rows=[])','    store = dict(control={},weights={},rows=[],tree={},checks=[])'),
        ('    pd.DataFrame(store["rows"])','    pd.DataFrame(store["checks"]).to_csv("tree_checks.csv",index=False)\n    pd.DataFrame(store["rows"])'),
        ('''        def scores(ix):
            return triple(models,(old[ix],new[ix]),a[ix])''','''        if variant=="SVM_MASK":
            assert all(model[3].coef_[0,-7]==0 for model in models)
        def scores(ix):
            z = triple(models,(old[ix],new[ix]),a[ix],raw[ix])
            part = "held" if ix is held else "calibration" if ix is cal else "threshold"
            if variant=="FULL":
                store["tree"][f,part] = z[:,2].copy()
            else:
                diff = float(np.max(np.abs(z[:,2]-store["tree"][f,part])))
                assert diff<=1e-10
                store["checks"].append(dict(fold=f,part=part,n=len(ix),max_delta=diff))
            return z''')]
    for old,new in changes:
        assert code.count(old)==1,old
        code = code.replace(old,new)
    compile(code,"train.py","exec")
    path.write_text(code)
    file = out/"kernel-metadata.json"
    meta = json.loads(file.read_bytes())
    meta.update(id="thomastedison/phisinglenai-b1-svm-034",title="PhisingLenAI B1 SVM 034")
    file.write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
