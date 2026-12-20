"""Prepare a private CPU job with frozen data and the original 008 output."""
import ast
import hashlib
import json
import sys
from pathlib import Path


def build(out):
    out.mkdir(exist_ok=False)
    root = Path("phisingml/training")
    script = (root/"kaggle_010.py").read_text()
    old = ast.parse((root/"kaggle_006.py").read_text())
    hashes = ast.literal_eval(next(n.value for n in old.body if isinstance(n, ast.Assign)
                                   and n.targets[0].id == "HASHES"))
    # Kaggle received the Windows CRLF manifest before Git normalized it to LF.
    manifest = Path("reports/freeze010.json").read_text().replace("\n", "\r\n")
    hashes["freeze010.json"] = hashlib.sha256(manifest.encode()).hexdigest()
    script = script.replace("LOCK = {}", "LOCK = "+repr(hashes))
    script = script.replace("from eval.ml.evaluate import metrics, group_ci",
                            Path("eval/ml/evaluate.py").read_text())
    compile(script, "score.py", "exec")
    (out/"score.py").write_text(script)
    meta = dict(id="thomastedison/phisinglenai-b1-010", title="PhisingLenAI B1 010",
                code_file="score.py", language="python", kernel_type="script",
                is_private=True, enable_gpu=False, enable_internet=False,
                dataset_sources=["thomastedison/phisinglenai-"+n for n in
                                 ("confirm-010", "lexical-006", "phresh-dev")],
                kernel_sources=["thomastedison/phisinglenai-b1-008"])
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
