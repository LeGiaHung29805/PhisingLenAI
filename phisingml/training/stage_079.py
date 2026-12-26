"""Rebuild ROOT inputs and the fixed B3 reference, then run paired refits."""
import csv
import json
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

from .stage_078 import build as previous


def build(out):
    root = Path("reports/kaggle-078")
    pins = json.loads((root/"sha256.json").read_bytes())
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)/"old"
        previous(folder)
        old = (folder/"train.py").read_bytes()
        meta = json.loads((folder/"kernel-metadata.json").read_bytes())
    assert hashlib.sha256(old).hexdigest()==pins["script_lf"]
    assert hashlib.sha256((root/"folds.csv").read_bytes()).hexdigest()==pins["files"]["folds.csv"]
    refs = {(int(r["seed"]),int(r["fold"]),r["route"]):(float(r["threshold"]),int(r["tp"]),int(r["fp"]))
            for r in csv.DictReader((root/"folds.csv").read_text().splitlines()) if r["arm"]=="ROOT"}
    assert len(refs)==50
    cfg = json.loads(Path("reports/kaggle-073/hyperparameters.json").read_bytes())
    code = old.decode().split("    out = dict(history=")[0]
    code = code[:code.index("def perturb78")] + code[code.index("def weights77"):]
    code = code.replace('spec="df7c31b",noise_seed=78','spec="1ee4377",cat_params=CB,platt=PL')
    code = code.replace('arms=ARMS','url=URL79,html=HTML79')
    code = code.replace('fixed[seed,k] = cal,h,cuts,q','fixed[seed,k] = learn,cal,h,cuts,q')
    code = code.replace('def run77():','def run79():')
    code += "    experiment79(locals())\n\n"
    code += f'REF.update({refs!r})\nCB={cfg["cat_params"]!r}\nPL={dict(cfg["lr"],C=cfg["platt_C"])!r}\n'
    code += Path(__file__).with_name("ablate_079.py").read_text()
    code += "\nwith threadpool_limits(limits=2):\n    run79()\n"
    compile(code,"train.py","exec")
    assert "noise_seed" not in code and "learn,cal,h,cuts,q" in code
    meta.update(id="thomastedison/phisinglenai-https-root-079",title="PhisingLenAI HTTPS Root 079")
    assert meta["is_private"] and not meta["enable_internet"]
    out.mkdir(exist_ok=True)
    (out/"train.py").write_bytes(code.encode())
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
