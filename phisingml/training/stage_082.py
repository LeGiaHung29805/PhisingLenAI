"""Private train-only replay of split history. No model or inference inputs."""
import ast
import json
import hashlib
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_080 import build as previous, cached


def rows_for(run, file="splits.csv"):
    rows = cached("kaggle-"+run, file)
    keys = [(int(r["seed"]),int(r["fold"]),r["role"],r["sha256"]) for r in rows
            if int(r["seed"]) and r.get("mode","base")=="base"]
    hashes = {tuple(r[:3]):r[-1] for r in keys}
    if len(keys)!=100 or len(hashes)!=100:
        raise ValueError("incomplete or duplicate roles "+run)
    return hashes


def build(out):
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)/"old"
        previous(folder)
        data = (folder/"source.py").read_bytes()
        meta = json.loads((folder/"kernel-metadata.json").read_bytes())
    assert hashlib.sha256(data).hexdigest()==json.loads(Path("reports/kaggle-080/sha256.json").read_bytes())["script_lf"]
    names = {"digest","verified","hash70","combined_groups","partitions65","partition","splits_for"}
    constants = {"CFG","LOCK","INFO","PARTITIONS","BRIDGE","SEEDS"}
    nodes = []
    for node in ast.parse(data).body:
        if isinstance(node,(ast.Import,ast.ImportFrom)):
            nodes.append(node)
        elif isinstance(node,ast.FunctionDef) and node.name in names:
            nodes.append(node)
        elif isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id in constants
                                                 for t in ast.walk(node.targets[0])):
            nodes.append(node)
    refs = {"original":rows_for("047"),"dom":rows_for("065","grouped_splits.csv"),"bridge":rows_for("073")}
    source = "\n".join(ast.unparse(n) for n in nodes)+"\n"
    source += Path(__file__).with_name("leakage_guard.py").read_text()
    source += f"\nREF82={refs!r}\n"
    source += Path(__file__).with_name("audit_082.py").read_text()+"\nrun82()\n"
    assert not any(isinstance(n,ast.Attribute) and n.attr.startswith("fit") for n in ast.walk(ast.parse(source)))
    meta.update(id="thomastedison/phisinglenai-split-audit-082",title="PhisingLenAI Split Audit 082",
                kernel_sources=[],dataset_sources=["thomastedison/phisinglenai-"+n for n in
                ("lexical-006","phresh-dev","templates-065","groups-070")])
    out.mkdir(exist_ok=True)
    (out/"source.py").write_bytes(source.encode())
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
