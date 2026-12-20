"""Stage frozen B1 component and slash diagnostics."""
import ast
import json
from pathlib import Path
import sys


def build(out):
    root = Path("phisingml/training")
    audit = json.loads(Path("reports/audit-017.json").read_bytes())
    cfg = {v:json.loads(Path(f"reports/kaggle-{v}/hyperparameters.json").read_bytes())
           for v in ("016","018")}
    pairs = json.loads(Path("reports/pairs-019.json").read_bytes())
    assert pairs["source"] == audit["inputs"]["uci.zip"]
    code = (root/"diagnose_019.py").read_text()
    for module, names in [("scale_011","digest, checked, load_inputs, margins"),
                          ("kaggle_005","choose"), ("evaluate_017","verified")]:
        src = (root/(module+".py")).read_text()
        funcs = [ast.get_source_segment(src,n) for n in ast.parse(src).body
                 if isinstance(n, ast.FunctionDef) and n.name in names.split(", ")]
        assert len(funcs) == len(names.split(", "))
        code = code.replace(f"from phisingml.training.{module} import {names}", "\n\n".join(funcs))
    code = code.replace("from eval.ml.evaluate import metrics",Path("eval/ml/evaluate.py").read_text())
    code = code.replace("CONFIG = None","CONFIG = "+repr(cfg)).replace("AUDIT = None","AUDIT = "+repr(audit))
    code = code.replace("PAIRS = None","PAIRS = "+repr(pairs))
    compile(code,"train.py","exec")
    out.mkdir(exist_ok=False)
    (out/"train.py").write_text(code)
    meta = dict(id="thomastedison/phisinglenai-b1-diagnosis-019",title="PhisingLenAI B1 Diagnosis 019",
                language="python",code_file="train.py",kernel_type="script",is_private=True,
                enable_gpu=False,enable_internet=False,
                kernel_sources=["thomastedison/phisinglenai-calibration-016","thomastedison/phisinglenai-b1-fpr-018"],
                dataset_sources=["thomastedison/phisinglenai-"+n for n in
                                 ("scale-011","lexical-006","external-017","pairs-019")])
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
