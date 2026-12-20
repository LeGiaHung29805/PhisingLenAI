"""Stage weighted B1 training with replay of the pinned private 016 outputs."""
import ast
import json
from pathlib import Path
import sys


def build(out):
    root = Path("phisingml/training")
    audit = json.loads(Path("reports/audit-017.json").read_bytes())
    cfg = json.loads(Path("reports/kaggle-016/hyperparameters.json").read_bytes())
    assert audit["extractor"] == cfg["lock"]["extractor"]
    code = (root/"train_018.py").read_text()
    for module, names in [("scale_011","digest, checked, load_inputs, margins"),
                          ("kaggle_005","choose"), ("evaluate_017","verified"),
                          ("calibrate_016","cap, score, pilot_validation, b3_score, plot")]:
        src = (root/(module+".py")).read_text()
        funcs = [ast.get_source_segment(src,n) for n in ast.parse(src).body
                 if isinstance(n, ast.FunctionDef) and n.name in names.split(", ")]
        assert len(funcs) == len(names.split(", "))
        code = code.replace(f"from phisingml.training.{module} import {names}", "\n\n".join(funcs))
    code = code.replace("from eval.ml.evaluate import group_ci, metrics",Path("eval/ml/evaluate.py").read_text())
    code = code.replace("CFG = None","CFG = "+repr(cfg)).replace("AUDIT = None","AUDIT = "+repr(audit))
    code = code.replace("B1 016 |", "B1 018 |")
    compile(code,"train.py","exec")
    out.mkdir(exist_ok=False)
    (out/"train.py").write_text(code)
    meta = dict(id="thomastedison/phisinglenai-b1-fpr-018",title="PhisingLenAI B1 FPR 018",
                language="python",code_file="train.py",kernel_type="script",is_private=True,
                enable_gpu=False,enable_internet=False,
                kernel_sources=["thomastedison/phisinglenai-calibration-016"],
                dataset_sources=["thomastedison/phisinglenai-"+n for n in
                                 ("scale-011","lexical-006","phresh-dev","external-017")])
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
