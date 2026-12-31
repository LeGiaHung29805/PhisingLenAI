"""Build a self-contained Kaggle script, including the shared threshold and metrics."""
import ast
import json
import sys
from pathlib import Path


def build(folder, owner, iteration="006"):
    assert iteration in ("006", "007", "008", "009")
    folder.mkdir(exist_ok=False)
    src = Path("phisingml/training/kaggle_006.py").read_text()
    shared = Path("phisingml/training/kaggle_005.py").read_text()
    choose = next(n for n in ast.parse(shared).body if isinstance(n, ast.FunctionDef) and n.name=="choose")
    src = src.replace("from phisingml.training.kaggle_005 import choose", ast.get_source_segment(shared, choose))
    src = src.replace("from eval.ml.evaluate import metrics", Path("eval/ml/evaluate.py").read_text())
    src = src.replace('iteration = "006"', f'iteration = "{iteration}"')
    compile(src, "train.py", "exec")
    (folder/"train.py").write_text(src)
    meta = dict(id=owner+"/phisinglenai-b1-"+iteration, title="PhisingLenAI B1 "+iteration, code_file="train.py",
                language="python", kernel_type="script", is_private=True, enable_gpu=False,
                enable_internet=False, dataset_sources=[owner+"/phisinglenai-"+i for i in
                    ("vn-dev", "phresh-dev", "lexical-006")])
    (folder/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__ == "__main__":
    build(Path(sys.argv[1]), *sys.argv[2:])
