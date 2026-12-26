"""Package a prediction-only Kaggle script with pinned artifacts and data."""
import ast
import csv
import json
from pathlib import Path
import sys


def function(module,name):
    code = Path(__file__).with_name(module+".py").read_text()
    node, = [n for n in ast.parse(code).body if isinstance(n,ast.FunctionDef) and n.name==name]
    return ast.get_source_segment(code,node)


def build(out):
    root = Path("reports/kaggle-075b")
    def load(path):
        return json.loads(Path(path).read_bytes())
    b1 = load("docs/specs/training/003-b1-b3-lock/baseline-b1.json")
    cfg = load("reports/kaggle-016/hyperparameters.json")
    b3 = {k:cfg[k] for k in ["b3","bundle_sha256","thresholds"]}
    data = load(root/"comp075.json")
    assert data["policy_sha"]==b1["policy_sha"] and data["extractor"]==cfg["lock"]["extractor"]
    assert data["context_sha"]==load("reports/kaggle-073/context073.json")["extractor"]
    cuts = {(int(row["seed"]),int(row["fold"]),row["route"]):float(row["threshold"])
            for row in csv.DictReader(Path("reports/kaggle-073/folds.csv").read_text().splitlines())
            if row["level"]=="pilot" and row["route"] in ("B1","W50")}
    assert len(cuts)==50
    params = dict(SK=cfg["sklearn"],CBV=cfg["catboost"],B1=b1,B3=b3,DATA=data,CUTS=cuts,
                  PINS=load(root/"pins075.json"))
    code = Path(__file__).with_name("infer_075b.py").read_text()
    code += "\n"+function("scale_011","margins")+"\n"+function("calibrate_016","b3_score")+"\n"
    code += "\n".join(f"{k}={v!r}" for k,v in params.items())
    code += "\nwith threadpool_limits(limits=2):\n    main()\n"
    assert not any(isinstance(n,ast.Attribute) and n.attr.startswith("fit") for n in ast.walk(ast.parse(code)))
    meta = dict(id="thomastedison/phisinglenai-compphish-075b",title="PhisingLenAI CompPhish 075B",
                code_file="infer.py",language="python",kernel_type="script",is_private=True,
                enable_gpu=False,enable_internet=False,dataset_sources=["thomastedison/phisinglenai-comp-075b"],
                kernel_sources=[b1["kernel"],"thomastedison/phisinglenai-calibration-016",
                                "thomastedison/phisinglenai-replay-075b"])
    out.mkdir()
    (out/"infer.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
