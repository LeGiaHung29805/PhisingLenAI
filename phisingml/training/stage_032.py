"""Build the private 032 job from the verified 031 replay and slice audit."""
import json
from pathlib import Path
import sys

from phisingml.training.stage_031 import build as stage_path


def build(out):
    stage_path(out)
    path = out/"train.py"
    code = path.read_text()
    hashes = json.loads(Path("reports/kaggle-031/hyperparameters.json").read_bytes())["weights"]
    start = code.index("DROP = {")
    end = code.index("def proxies",start)
    code = code[:start] + "EXPECTED_WEIGHTS = "+repr(hashes)+'''
FACTORS = {"FULL":3, "UNIFORM":1}


def fit_weights(variant,y,raw):
    if variant=="FULL":
        return trial_weights("B",y,raw)
    assert variant=="UNIFORM"
    return np.ones(len(y),dtype=float)


''' + code[end:]
    changes = [
        ('run="031"', 'run="032"'),
        ("nonroot_positive_factor=3","nonroot_positive_factor=FACTORS"),
        ("variants=DROP","variants=FACTORS"),
        ("for variant in DROP:", "for variant in FACTORS:"),
        ("a = ablate(raw,variant)", "a = raw"),
        ('w = trial_weights("B",y[fit],raw[fit])','w = fit_weights(variant,y[fit],raw[fit])'),
        ('    assert checksum==store["weights"].setdefault(f,checksum)', '''    if variant=="FULL":
        assert checksum==EXPECTED_WEIGHTS[str(f)]
    else:
        assert np.all(w==1)
    assert np.isclose(w.mean(),1)
    record = dict(sha256=checksum,n=len(w),above_one=int(sum(w>1)),
                  minimum=float(w.min()),maximum=float(w.max()))
    store["weights"].setdefault(variant,{})[f] = record
    log("WEIGHTS",variant,f,record)''')]
    for old,new in changes:
        assert code.count(old)==1,old
        code = code.replace(old,new)
    compile(code,"train.py","exec")
    path.write_text(code)
    file = out/"kernel-metadata.json"
    meta = json.loads(file.read_bytes())
    meta.update(id="thomastedison/phisinglenai-b1-weights-032",title="PhisingLenAI B1 Weights 032")
    file.write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
