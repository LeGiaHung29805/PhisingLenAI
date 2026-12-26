"""Stage frozen inference from Kaggle outputs, using the verified 076 data loader."""
import ast
import csv
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from .stage_076 import build as old


def cached(folder,name):
    root = Path("reports")/folder
    data = (root/name).read_bytes()
    assert hashlib.sha256(data).hexdigest()==json.loads((root/"sha256.json").read_bytes())["files"][name]
    return list(csv.DictReader(data.decode().splitlines()))


def build(out):
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)/"prior"
        old(folder)
        data = (folder/"source.py").read_bytes()
        meta = json.loads((folder/"kernel-metadata.json").read_bytes())
    assert hashlib.sha256(data).hexdigest()==json.loads(Path("reports/kaggle-076/sha256.json").read_bytes())["script_lf"]
    sha, = [r["sha256"] for r in cached("kaggle-079","history.csv") if r["block"]=="ROOT"]
    ref = {(r["route"],int(r["seed"])):(int(r["tp"]),int(r["fp"])) for r in cached("kaggle-079","metrics.csv")
           if r["arm"]=="ROOT" and r["subset"]=="html"}
    code = data.decode()
    code = code[:code.index("def decompose")] + code[code.index("def international"):code.index("        pair.append(profile")]
    code += """        d = gap>=0
        assert (len(y),sum(d & (y==1)),sum(d & (y==0)))==dict(validation=(4000,802,60),uci=(179171,48145,2152))[tag]
        profile80(out,tag,"B1_022",y,g,a,d)
"""
    code += f"ROOT_SHA={sha!r}\nEXPECTED={ref!r}\n"
    code += Path(__file__).with_name("cache_080.py").read_text()
    code += "\nwith threadpool_limits(limits=2):\n    run80()\n"
    assert not any(isinstance(n,ast.Attribute) and n.attr.startswith("fit") for n in ast.walk(ast.parse(code)))
    meta["dataset_sources"].remove("thomastedison/phisinglenai-context-073")
    meta["kernel_sources"].append("thomastedison/phisinglenai-https-root-079")
    meta.update(id="thomastedison/phisinglenai-source-cache-080",title="PhisingLenAI Source Cache 080")
    out.mkdir(exist_ok=True)
    (out/"source.py").write_bytes(code.encode())
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
