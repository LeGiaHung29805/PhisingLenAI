"""Package the private paired study with pinned 047, 051 and 059 inputs."""
import csv
import inspect
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from phisingml.datasets.prepare_059 import signature, digest, dom
from .stage_047 import build as previous
from .stage_058 import cutoffs
from .bias_058 import fixed
from .study_055 import variant


def pinned(path):
    sha = digest(path)
    assert sha == json.loads(path.with_name("sha256.json").read_bytes())["files"][path.name]
    return sha


def build(out):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        previous(base)
        source = (base/"stability.py").read_text()
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    sha, cuts = cutoffs()
    path = Path("reports/kaggle-051/b3.csv")
    b3_sha = pinned(path)
    for row in csv.DictReader(path.read_text().splitlines()):
        if row["part"] == "tune":
            cuts[int(row["seed"]), int(row["fold"]), "B3"] = float(row["threshold"])
    assert len(cuts) == 100
    path = Path("reports/kaggle-059/dom059.json")
    info = json.loads(path.read_bytes())
    assert info["names"] == list(dom.NAMES)
    contract = dict(CUT_SHA=sha, B3_SHA=b3_sha, CUTS=cuts, META_SHA=pinned(path), INFO=info)
    code = source.split("def decisions(")[0]+"\n"+source[source.index("def stats("):source.index("def run():")]
    old = "pd.read_parquet(path).iloc[ix]"
    assert code.count(old) == 1
    code = code.replace(old, 'pd.read_parquet(path, filters=[("split","=","train")])')
    code += "\n".join(f"{k} = {v!r}" for k,v in contract.items())+"\n"
    for fn in (signature, fixed, variant):
        code += inspect.getsource(fn)+"\n"
    code += Path(__file__).with_name("ablation_060.py").read_text()
    compile(code, "ablation.py", "exec")
    meta.update(id="thomastedison/phisinglenai-dom-ablation-060",
                title="PhisingLenAI DOM Ablation 060", code_file="ablation.py")
    meta["dataset_sources"].append("thomastedison/phisinglenai-dom-059")
    out.mkdir(exist_ok=False)
    (out/"ablation.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
