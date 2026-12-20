"""Package verified CatBoost weights into the private temporary Kaggle script only."""
import ast
import base64
import hashlib
import json
from pathlib import Path
import sys
import tempfile


def frozen_b3():
    import joblib
    folder = Path("artifacts/runs/tuning-001")
    path = folder/"B3-CatBoost.joblib"
    expected = "cc1140f781a8aa0ac45c38434980eceffdca5dceac541a2b08b894380ef4a505"
    record = json.loads((folder/"run.json").read_bytes())["models"]["B3-CatBoost"]["validation"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected or record["sha256"] != expected:
        raise ValueError("Unverified B3")
    bundle = joblib.load(path)
    assert list(bundle["names"]) == json.loads(Path("src/phisinglenai/features/schema.json").read_bytes())
    assert bundle["model"].tree_count_ == 180 and list(bundle["columns"]) == list(range(62))
    cal = bundle["calibration"]
    assert cal.classes_.tolist() == [0, 1] and cal.coef_.shape == (1, 1)
    with tempfile.TemporaryDirectory() as tmp:
        cbm = Path(tmp)/"frozen.cbm"
        bundle["model"].save_model(str(cbm))
        data = cbm.read_bytes()
    return dict(original=expected, cbm_sha=hashlib.sha256(data).hexdigest(),
                slope=float(cal.coef_[0, 0]), intercept=float(cal.intercept_[0]),
                threshold=float(bundle["threshold"]), brier=record["brier"]), base64.b64encode(data).decode()


def build(out):
    if Path.cwd() in out.resolve().parents or out.resolve() == Path.cwd():
        raise ValueError("Use a temporary directory outside the repository")
    root = Path("phisingml/training")
    contract = json.loads(Path("docs/specs/training/003-b1-b3-lock/features.json").read_bytes())
    for name, sha in contract["sha256"].items():
        assert hashlib.sha256((Path("src/phisinglenai/features")/name).read_bytes().replace(b"\r\n",b"\n")).hexdigest() == sha
    manifest = json.loads(Path("reports/scale-011.json").read_bytes())
    lock = {k:manifest[k] for k in ("revision","extractor","summary")}
    assert lock["extractor"] == contract["sha256"]["web.py"]
    lock["hashes"] = {k:manifest["hashes"][k] for k in ("lex011.npz","numeric011.npy","split011.npz")}
    tree = ast.parse((root/"kaggle_006.py").read_text())
    old = ast.literal_eval(next(n.value for n in tree.body if isinstance(n, ast.Assign) and n.targets[0].id=="HASHES"))
    pilot = {k:v for k,v in old.items() if k.startswith("intl") or k == "phresh005.parquet"}
    script = (root/"calibrate_016.py").read_text()
    for module, names in [("scale_011","digest, checked, load_inputs, margins"), ("kaggle_005","choose")]:
        src = (root/(module+".py")).read_text()
        funcs = [ast.get_source_segment(src,n) for n in ast.parse(src).body
                 if isinstance(n, ast.FunctionDef) and n.name in names.split(", ")]
        assert len(funcs) == len(names.split(", "))
        script = script.replace(f"from phisingml.training.{module} import {names}", "\n\n".join(funcs))
    script = script.replace("from eval.ml.evaluate import metrics", Path("eval/ml/evaluate.py").read_text())
    frozen, encoded = frozen_b3()
    for name, data in [("LOCK",lock), ("PILOT",pilot), ("B3",frozen), ("CBM",encoded)]:
        script = script.replace(name+" = None",name+" = "+repr(data))
    compile(script,"train.py","exec")
    out.mkdir(exist_ok=False)
    (out/"train.py").write_text(script)
    meta = dict(id="thomastedison/phisinglenai-calibration-016", title="PhisingLenAI Calibration 016",
                language="python", code_file="train.py", kernel_type="script", is_private=True,
                enable_gpu=False, enable_internet=False,
                dataset_sources=["thomastedison/phisinglenai-"+s for s in ("scale-011","lexical-006","phresh-dev")])
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
