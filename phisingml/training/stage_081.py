"""Pin development-only evidence for a frozen forensic replay."""
import ast
import json
import hashlib
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from .stage_080 import build as previous,cached


def evidence():
    hashes = {}
    for run in ("047","073"):
        for r in cached("kaggle-"+run,"splits.csv"):
            if int(r["seed"]):
                hashes[run,int(r["seed"]),int(r["fold"]),r["role"]] = r["sha256"]
    assert len(hashes)==200
    prior = [{k:r[k] for k in ("seed","fold","part","route","threshold","tp","fp","tn","fn")}
             for r in cached("kaggle-047","folds.csv")
             if int(r["seed"]) and r["budget"]=="15" and r["route"] in ("B1","W50")]
    assert len(prior)==100
    reuse,arms = [],[]
    for run in ("077","078","079"):
        data = [r for r in cached("kaggle-"+run,"metrics.csv") if r["route"]=="W50" and r["subset"]=="https_root"]
        reuse.append((run,len(data)//5,sum(int(r["n"]) for r in data)))
        if run=="079":
            arms = [(r["arm"],int(r["seed"]),int(r["fp"]),int(r["tn"])) for r in data]
    old, = [r for r in cached("kaggle-080","profiles.csv") if r["route"]=="W50" and r["subset"]=="https_root"]
    assert int(old["negative"])==967 and int(old["positive"])==1699
    return dict(HASH81=hashes,PRIOR81=prior,ARMS81=arms,REUSE81=reuse)


def build(out):
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)/"old"
        previous(folder)
        raw = (folder/"source.py").read_bytes()
        meta = json.loads((folder/"kernel-metadata.json").read_bytes())
    assert hashlib.sha256(raw).hexdigest()==json.loads(Path("reports/kaggle-080/sha256.json").read_bytes())["script_lf"]
    body = raw.decode()
    code = body[:body.index("def international")] + body[body.index("ROOT_SHA="):body.index("def stats80")]
    code += "\n".join(f"{key}={value!r}" for key,value in evidence().items())+"\n"
    code += Path(__file__).with_name("audit_081.py").read_text()
    code += "\nwith threadpool_limits(limits=2):\n    run81()\n"
    assert not any(isinstance(t,ast.Attribute) and t.attr.startswith("fit") for t in ast.walk(ast.parse(code)))
    meta["dataset_sources"].remove("thomastedison/phisinglenai-external-017")
    meta["kernel_sources"].remove("thomastedison/phisinglenai-b1-fusion-022")
    meta.update(id="thomastedison/phisinglenai-audit-081",title="PhisingLenAI Audit 081")
    out.mkdir(exist_ok=True)
    (out/"source.py").write_bytes(code.encode())
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
