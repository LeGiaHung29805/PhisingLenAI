"""Package the 047 helpers and only the registered scalar cutoffs."""
import csv
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_047 import build as previous


def cutoffs():
    root = Path("reports/kaggle-047")
    path = root/"folds.csv"
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    assert sha==json.loads((root/"sha256.json").read_bytes())["files"][path.name]
    cuts = {}
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            if row["part"]=="tune" and row["budget"]=="15" and row["seed"]!="0":
                key = int(row["seed"]),int(row["fold"]),row["route"]
                assert key not in cuts
                cuts[key] = float(row["threshold"])
    assert len(cuts)==75
    return sha,cuts


def build(out):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        previous(base)
        source = (base/"stability.py").read_text()
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    sha,cuts = cutoffs()
    assert source.count("def run():")==1
    prefix = source.split("def run():")[0]
    code = prefix+f"CUT_SHA = {sha!r}\nCUTS = {cuts!r}\n"+Path(__file__).with_name("bias_058.py").read_text()
    compile(code,"bias.py","exec")
    meta.update(id="thomastedison/phisinglenai-url-bias-058",
                title="PhisingLenAI URL Bias 058",code_file="bias.py")
    out.mkdir(exist_ok=False)
    (out/"bias.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
