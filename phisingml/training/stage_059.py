"""Stage the private coverage job with verified manifests only."""
import csv
import hashlib
import inspect
import json
from pathlib import Path
import sys

from phisingml.datasets.prepare_059 import signature, SPLIT, REV, dom, digest


def build(info_path,out):
    info = json.loads(info_path.read_bytes())
    cfg = json.loads(Path("reports/kaggle-022/hyperparameters.json").read_bytes())
    assert info["revision"]==REV==cfg["lock"]["revision"]
    assert info["split"]==SPLIT==cfg["pilot_split"]
    assert info["names"]==list(dom.NAMES)
    table = Path("reports/kaggle-058/slices.csv")
    assert digest(table)==json.loads(table.with_name("sha256.json").read_bytes())["files"][table.name]
    expected = {}
    with table.open(newline="") as f:
        for row in csv.DictReader(f):
            if (row["route"],row["trial"],row["seed"])==("B1","base","47"):
                c = 2*int(row["https"])+int(row["root"])
                expected[c,1] = int(row["tp"])+int(row["fn"])
                expected[c,0] = int(row["tn"])+int(row["fp"])
    assert len(expected)==8
    defs = dict(INFO=info,PILOT=cfg["pilot"],EXPECTED=expected,META_SHA=hashlib.sha256(info_path.read_bytes()).hexdigest())
    contract = "\n".join(f"{k} = {v!r}" for k,v in defs.items())+"\n\n"+inspect.getsource(signature)
    code = Path(__file__).with_name("coverage_059.py").read_text().replace("# CONTRACT",contract)
    compile(code,"coverage.py","exec")
    out.mkdir(exist_ok=False)
    (out/"coverage.py").write_text(code)
    meta = dict(id="thomastedison/phisinglenai-dom-coverage-059",title="PhisingLenAI DOM Coverage 059",
                language="python",kernel_type="script",code_file="coverage.py",
                is_private=True,enable_gpu=False,enable_internet=False,kernel_sources=[],
                dataset_sources=["thomastedison/phisinglenai-"+s for s in ("phresh-dev","lexical-006","dom-059")])
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]),Path(sys.argv[2]))
