"""Stage an offline CPU script against the private VN 012 feature matrices."""
import ast
import json
import sys
from pathlib import Path


def build(folder):
    code = Path("phisingml/training/vn_014.py").read_text()
    shared = Path("phisingml/training/kaggle_005.py").read_text()
    node = next(n for n in ast.parse(shared).body if isinstance(n, ast.FunctionDef) and n.name == "choose")
    code = code.replace("from phisingml.training.kaggle_005 import choose", ast.get_source_segment(shared, node))
    code = code.replace("from eval.ml.evaluate import metrics", Path("eval/ml/evaluate.py").read_text())
    code = code.replace("LOCK = {}", "LOCK = " + repr(json.loads(Path("reports/vn-012.json").read_bytes())))
    compile(code, "train.py", "exec")
    folder.mkdir(exist_ok=False)
    (folder / "train.py").write_text(code)
    meta = dict(id="thomastedison/phisinglenai-vn-stability-014", title="PhisingLenAI VN Stability 014",
                language="python", kernel_type="script", code_file="train.py", is_private=True,
                enable_internet=False, enable_gpu=False, dataset_sources=["thomastedison/phisinglenai-vn-012"])
    (folder / "kernel-metadata.json").write_text(json.dumps(meta))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
