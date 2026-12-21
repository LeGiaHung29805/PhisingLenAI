"""Stage feature trials against 022."""
import ast
import json
from pathlib import Path
import sys


def build(out):
    root = Path("phisingml/training")
    audit = json.loads(Path("reports/audit-017.json").read_bytes())
    cfg = json.loads(Path("reports/kaggle-022/hyperparameters.json").read_bytes())
    assert audit["extractor"] == cfg["lock"]["extractor"]
    import hashlib
    policy = json.loads(Path("reports/root-020.json").read_bytes())
    assert hashlib.sha256((root/"b1_020.py").read_bytes().replace(b"\r\n",b"\n")).hexdigest() == policy["policy_sha"]

    code = (root/"train_028.py").read_text()
    code = code.replace("ROOT = None","ROOT = "+repr(policy))
    source = json.loads(Path("reports/channels-026.json").read_bytes())
    sha = hashlib.sha256((root/"b1_026.py").read_bytes().replace(b"\r\n",b"\n")).hexdigest()
    second = json.loads(Path("reports/kaggle-026/hyperparameters.json").read_bytes())
    assert sha==second["features_sha"] and second["channels"]==source
    assert second["baseline_sha"]==cfg["bundle_sha256"] and second["lock"]==cfg["lock"]
    sha = hashlib.sha256((root/"b1_027.py").read_bytes().replace(b"\r\n",b"\n")).hexdigest()
    avg = json.loads(Path("reports/kaggle-027/hyperparameters.json").read_bytes())
    assert avg["selected"]=="AVG" and avg["features_sha"]==sha
    assert avg["second_sha"]==second["bundle_sha256"] and avg["baseline_sha"]==cfg["bundle_sha256"]
    code = code.replace("AVG = None","AVG = "+repr(avg))
    code = code.replace("SECOND = None","SECOND = "+repr(second))
    code = code.replace("CHANNELS = None","CHANNELS = "+repr(source)).replace("FEATURE_SHA = None","FEATURE_SHA = "+repr(sha))
    for module, names in [("train_023","prepare"),
                          ("train_026","mapping, remap, fit_linear"),("b1_027","triple, combine, fusion_parts"),
                          ("train_021","trial_weights"),
                          ("train_020","patches, apply_patch"),
                          ("scale_011","digest, checked, load_inputs"), ("b1_026","weighted, margins"),
                          ("kaggle_005","choose"), ("evaluate_017","verified"),
                          ("calibrate_016","score, pilot_validation, b3_score")]:
        src = (root/(module+".py")).read_text()
        funcs = [ast.get_source_segment(src,n) for n in ast.parse(src).body
                 if isinstance(n, ast.FunctionDef) and n.name in names.split(", ")]
        assert len(funcs) == len(names.split(", "))
        code = code.replace(f"from phisingml.training.{module} import {names}", "\n\n".join(funcs))
    patch = Path("phisingml/datasets/patch_020.py").read_text()
    fn = next(n for n in ast.parse(patch).body if isinstance(n,ast.FunctionDef) and n.name=="fingerprints")
    code = code.replace("from phisingml.datasets.patch_020 import fingerprints",ast.get_source_segment(patch,fn))
    code = code.replace("from eval.ml.evaluate import group_ci, metrics",Path("eval/ml/evaluate.py").read_text())
    code = code.replace("CFG = None","CFG = "+repr(cfg)).replace("AUDIT = None","AUDIT = "+repr(audit))
    compile(code,"train.py","exec")
    out.mkdir(exist_ok=False)
    (out/"train.py").write_text(code)
    meta = dict(id="thomastedison/phisinglenai-b1-stability-028",title="PhisingLenAI B1 Stability 028",
                language="python",code_file="train.py",kernel_type="script",is_private=True,
                enable_gpu=False,enable_internet=False,
                kernel_sources=["thomastedison/phisinglenai-calibration-016",
                                "thomastedison/phisinglenai-b1-fusion-022","thomastedison/phisinglenai-b1-host-path-026","thomastedison/phisinglenai-b1-fusion-027"],
                dataset_sources=["thomastedison/phisinglenai-"+n for n in
                                 ("scale-011","lexical-006","phresh-dev","root-020","channels-026")])
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
