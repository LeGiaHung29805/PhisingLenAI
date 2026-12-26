"""Assemble an offline inference job using an allowlist of old training helpers."""
import ast
import csv
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .replay_075b import build as replay


def build(out):
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)/"base"
        replay(folder)
        body = (folder/"freeze.py").read_text()
        meta = json.loads((folder/"kernel-metadata.json").read_bytes())
    helpers = set("digest margins verified patches fingerprints apply_patch inputs partition splits_for partitions65 combined_groups hash70 scale70".split())
    constants = set("CFG LOCK PILOT ROOT SEEDS INFO PARTITIONS AXES BRIDGE DATA73".split())
    nodes = []
    for node in ast.parse(body).body:
        if isinstance(node, (ast.Import,ast.ImportFrom)):
            nodes.append(node)
        elif isinstance(node,ast.FunctionDef) and node.name in helpers:
            nodes.append(node)
        elif isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id in constants
                                                 for t in ast.walk(node.targets[0])):
            nodes.append(node)
    def read(path):
        return json.loads(Path(path).read_bytes())
    def rows(name):
        return csv.DictReader(Path("reports/kaggle-073/"+name+".csv").read_text().splitlines())
    held = {(int(r["seed"]),int(r["fold"])):r["sha256"] for r in rows("splits") if r["role"]=="held"}
    refs = {}
    for r in rows("folds"):
        if r["level"]=="pilot" and r["route"] in ("B1","B3","W50"):
            refs[int(r["seed"]),int(r["fold"]),r["route"]] = (float(r["threshold"]),int(r["tp"]),int(r["fp"]))
    for r in rows("content_folds"):
        if r["arm"]=="combined" and r["route"]=="W50":
            refs[int(r["seed"]),int(r["fold"]),"W073"] = (float(r["threshold"]),int(r["tp"]),int(r["fp"]))
    assert len(held)==25 and len(refs)==100
    b1 = read("docs/specs/training/003-b1-b3-lock/baseline-b1.json")
    pins = read("reports/kaggle-075b/pins075.json")
    args = dict(B1=b1,PINS=pins,HELD=held,REF=refs,EXT=read("reports/audit-017.json")["hashes"],
                PATCH=read("reports/kaggle-022/hyperparameters.json")["normalization"]["hashes"])
    code = "\n".join(ast.unparse(n) for n in nodes)+"\n"
    code += "\n".join(f"{k}={v!r}" for k,v in args.items())+"\n"
    code += Path(__file__).with_name("source_076.py").read_text()
    code += "\nwith threadpool_limits(limits=2):\n    run76()\n"
    assert not any(isinstance(n,ast.Attribute) and n.attr.startswith("fit") for n in ast.walk(ast.parse(code)))
    meta.update(id="thomastedison/phisinglenai-source-fpr-076",title="PhisingLenAI Source FPR 076",
                code_file="source.py",kernel_sources=[b1["kernel"],meta["id"]])
    meta["dataset_sources"] = ["thomastedison/phisinglenai-"+s for s in (
        "scale-011","groups-070","root-020","lexical-006","phresh-dev","templates-065",
        "context-073","axes-066","external-017")]
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    out.mkdir(exist_ok=True)
    (out/"source.py").write_bytes(code.encode())
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
