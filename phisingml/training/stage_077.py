"""Build a private train-only 077 experiment from the verified 076 split helpers."""
import ast
import csv
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_076 import build as previous
from .replay_075b import build as original


def build(out):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"old"
        previous(base)
        code = (base/"source.py").read_bytes()
        assert hashlib.sha256(code).hexdigest()==json.loads(Path("reports/kaggle-076/sha256.json").read_bytes())["script_lf"]
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
        src = Path(tmp)/"train"
        original(src)
        old = (src/"freeze.py").read_text()
    nodes = []
    for node in ast.parse(code).body:
        if isinstance(node,ast.FunctionDef) and node.name=="decompose":
            break
        if isinstance(node,ast.Assign) and ast.unparse(node.targets[0]) in ("B1","EXT","PATCH","DATA73"):
            continue
        nodes.append(node)
    for node in ast.parse(old).body:
        if isinstance(node,ast.FunctionDef) and node.name in ("trial_weights","prepare","candidates"):
            nodes.append(node)
        if isinstance(node,ast.Assign) and ast.unparse(node.targets[0])=="POOL_SHA":
            nodes.append(node)
    rows = csv.DictReader(Path("reports/kaggle-073/splits.csv").read_text().splitlines())
    split = {(int(r["seed"]),int(r["fold"]),r["role"]):r["sha256"] for r in rows}
    assert len(split)==100
    code = "\n".join(ast.unparse(node) for node in nodes)+f"\nSPLIT={split!r}\n"
    code += Path(__file__).with_name("root_077.py").read_text()
    code += "\nwith threadpool_limits(limits=2):\n    run77()\n"
    compile(code,"train.py","exec")
    meta.update(id="thomastedison/phisinglenai-root-https-077",title="PhisingLenAI Root HTTPS 077",
                code_file="train.py",kernel_sources=["thomastedison/phisinglenai-replay-075b"])
    meta["dataset_sources"] = [s for s in meta["dataset_sources"] if not s.endswith(("external-017","context-073"))]
    assert len(meta["dataset_sources"])==7 and not meta["enable_internet"] and meta["is_private"]
    out.mkdir(exist_ok=True)
    (out/"train.py").write_bytes(code.encode())
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
