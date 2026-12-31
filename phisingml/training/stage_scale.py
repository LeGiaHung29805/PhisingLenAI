"""Build a standalone offline Kaggle CPU submission for the scale study."""
import ast
import json
from pathlib import Path
import sys


def build(out, manifest=Path("reports/scale-011.json")):
    root = Path("phisingml/training")
    script = (root/"scale_011.py").read_text()
    shared = (root/"kaggle_005.py").read_text()
    choose = next(n for n in ast.parse(shared).body if isinstance(n, ast.FunctionDef) and n.name == "choose")
    old = ast.parse((root/"kaggle_006.py").read_text())
    hashes = ast.literal_eval(next(n.value for n in old.body if isinstance(n, ast.Assign)
                                   and n.targets[0].id == "HASHES"))
    script = script.replace("from phisingml.training.kaggle_005 import choose", ast.get_source_segment(shared, choose))
    script = script.replace("from eval.ml.evaluate import group_ci, metrics", Path("eval/ml/evaluate.py").read_text())
    script = script.replace("PILOT = {}", "PILOT = "+repr(hashes))
    script = script.replace("LOCK = {}", "LOCK = "+repr(json.loads(manifest.read_bytes())))
    compile(script, "train.py", "exec")
    out.mkdir(exist_ok=False)
    (out/"train.py").write_text(script)
    meta = dict(id="thomastedison/phisinglenai-scale-b1-011", title="PhisingLenAI Scale B1 011",
                language="python", code_file="train.py", kernel_type="script", is_private=True,
                enable_gpu=False, enable_internet=False,
                dataset_sources=["thomastedison/phisinglenai-scale-011",
                                 "thomastedison/phisinglenai-lexical-006"])
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
