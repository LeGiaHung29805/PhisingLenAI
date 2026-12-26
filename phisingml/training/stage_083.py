"""Package the train-only ROOT estimator and split checks, never historical cuts."""
import ast
import hashlib
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from .stage_077 import build as previous


def build(out, commit):
    if not re.fullmatch("[a-f0-9]{40}", commit):
        raise ValueError("use the full source commit")
    with TemporaryDirectory() as tmp:
        old = Path(tmp) / "root"
        previous(old)
        src = (old / "train.py").read_bytes()
        meta = json.loads((old / "kernel-metadata.json").read_bytes())
    pins = json.loads(Path("reports/kaggle-077/sha256.json").read_bytes())
    assert hashlib.sha256(src).hexdigest() == pins["script_lf"]
    base = Path(__file__).parent
    helpers = set(("digest margins verified patches apply_patch fingerprints inputs partition "
                   "splits_for partitions65 combined_groups hash70 cells trial_weights candidates "
                   "prepare weights77 cut cross81").split())
    tables = set("CFG LOCK INFO PARTITIONS SEEDS BRIDGE POOL_SHA SPLIT CB LR".split())
    code = []
    for i, source in enumerate((src, (base / "fusion_046.py").read_bytes(),
                                (base / "audit_081.py").read_bytes())):
        allowed = (helpers - {"cut", "cross81"}, {"cut"}, {"cross81"})[i]
        for n in ast.parse(source).body:
            if (i == 0 and isinstance(n, (ast.Import, ast.ImportFrom))
                    or isinstance(n, ast.FunctionDef) and n.name in allowed
                    or isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in tables
                                                         for t in ast.walk(n.targets[0]))):
                code.append(ast.unparse(n))
    evidence = Path("reports/kaggle-082")
    data = (evidence / "proofs.json").read_bytes()
    hashes = json.loads((evidence / "sha256.json").read_bytes())["files"]
    assert hashlib.sha256(data).hexdigest() == hashes["proofs.json"]
    splits = {(p["seed"], p["fold"]): p for p in json.loads(data) if p["grouping"] == "bridge"}
    assert len(splits) == 25
    code += [f"PROOFS83 = {splits!r}", f"COMMIT83 = {commit!r}"]
    for name in ("leakage_guard.py", "nested_083.py"):
        code.append((base / name).read_text(encoding="utf-8"))
    code.append("with threadpool_limits(limits=2):\n    run83()")
    script = "\n".join(code) + "\n"
    compile(script, "train.py", "exec")
    names = {n.id for n in ast.walk(ast.parse(script)) if isinstance(n, ast.Name)}
    assert helpers <= names and not names.intersection({"REF", "CUTS", "PINS", "PRIOR81", "scale70"})
    meta.update(id="thomastedison/phisinglenai-root-nested-083",
                title="PhisingLenAI ROOT Nested 083", kernel_sources=[],
                dataset_sources=["thomastedison/phisinglenai-" + x for x in
                                 ("scale-011", "groups-070", "root-020", "lexical-006",
                                  "phresh-dev", "templates-065")])
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    out.mkdir(exist_ok=True)
    (out / "train.py").write_bytes(script.encode())
    (out / "kernel-metadata.json").write_text(json.dumps(meta))


if __name__ == "__main__":
    build(Path(sys.argv[1]), sys.argv[2])
