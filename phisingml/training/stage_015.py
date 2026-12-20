"""Stage only the verified loading and inference functions from run 011."""
import ast
import hashlib
import json
import sys
from pathlib import Path


def build(out):
    root = Path("phisingml/training")
    contract = json.loads(Path("docs/specs/training/003-b1-b3-lock/features.json").read_bytes())
    for name, expected in contract["sha256"].items():
        data = (Path("src/phisinglenai/features") / name).read_bytes().replace(b"\r\n", b"\n")
        assert hashlib.sha256(data).hexdigest() == expected
    manifest = json.loads(Path("reports/scale-011.json").read_bytes())
    assert manifest["extractor"] == contract["sha256"]["web.py"]
    lock = {k:manifest[k] for k in ("revision", "extractor", "summary")}
    lock["hashes"] = {k:manifest["hashes"][k] for k in ("lex011.npz", "numeric011.npy", "split011.npz")}
    old = ast.parse((root/"kaggle_006.py").read_text())
    hashes = ast.literal_eval(next(n.value for n in old.body if isinstance(n, ast.Assign)
                                   and n.targets[0].id == "HASHES"))
    pilot = {k:v for k,v in hashes.items() if k.startswith("intl")}
    script = (root/"tune_015.py").read_text()
    for module, names in [("scale_011", "digest, checked, load_inputs, margins"),
                          ("kaggle_005", "choose")]:
        src = (root/(module+".py")).read_text()
        funcs = [ast.get_source_segment(src, n) for n in ast.parse(src).body
                 if isinstance(n, ast.FunctionDef) and n.name in names.split(", ")]
        assert len(funcs) == len(names.split(", "))
        script = script.replace(f"from phisingml.training.{module} import {names}", "\n\n".join(funcs))
    script = script.replace("from eval.ml.evaluate import metrics", Path("eval/ml/evaluate.py").read_text())
    script = script.replace("PILOT = {}", "PILOT = "+repr(pilot))
    script = script.replace("LOCK = {}", "LOCK = "+repr(lock))
    compile(script, "train.py", "exec")
    out.mkdir(exist_ok=False)
    (out/"train.py").write_text(script)
    meta = dict(id="thomastedison/phisinglenai-b1-tuning-015", title="PhisingLenAI B1 Tuning 015",
                language="python", code_file="train.py", kernel_type="script", is_private=True,
                enable_gpu=False, enable_internet=False,
                dataset_sources=["thomastedison/phisinglenai-scale-011",
                                 "thomastedison/phisinglenai-lexical-006"])
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
