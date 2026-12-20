"""Build a private offline Kaggle job using the original 011 output."""
import ast
import json
import sys
from pathlib import Path


def functions(path, names):
    source = Path(path).read_text()
    return "\n\n".join(ast.get_source_segment(source, node) for node in ast.parse(source).body
                       if isinstance(node, ast.FunctionDef) and node.name in names)


def build(out):
    code = Path("phisingml/training/vn_012.py").read_text()
    code = code.replace("from eval.ml.evaluate import metrics", Path("eval/ml/evaluate.py").read_text())
    code = code.replace("from phisingml.training.scale_011 import fit, margins",
                        functions("phisingml/training/scale_011.py", {"fit","margins"}))
    code = code.replace("from phisingml.training.kaggle_005 import choose",
                        functions("phisingml/training/kaggle_005.py", {"choose"}))
    code = code.replace("LOCK = {}", "LOCK = "+repr(json.loads(Path("reports/vn-012.json").read_bytes())))
    compile(code, "train.py", "exec")
    out.mkdir(exist_ok=False)
    (out/"train.py").write_text(code)
    meta = dict(id="thomastedison/phisinglenai-vn-transfer-012", title="PhisingLenAI VN Transfer 012",
                language="python", kernel_type="script", code_file="train.py",
                is_private=True, enable_gpu=False, enable_internet=False,
                dataset_sources=["thomastedison/phisinglenai-vn-012"],
                kernel_sources=["thomastedison/phisinglenai-scale-b1-011"])
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
