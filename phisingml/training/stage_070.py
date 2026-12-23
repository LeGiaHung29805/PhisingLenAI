"""Use the locked pilot runtime and masked scale package offline."""
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_069 import build as previous


def build(out):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        previous(base)
        source = (base/"mining.py").read_text()
        expected = json.loads(Path("reports/kaggle-069/sha256.json").read_bytes())["script"]
        assert hashlib.sha256(source.replace("\n","\r\n").encode()).hexdigest()==expected
        prefix = source.split('"""Mine only cross-fitted')[0]
        assert "def run():" not in prefix and "def balance67" in prefix
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    data = json.loads(Path("reports/kaggle-070/groups070.json").read_bytes())
    baseline = json.loads(Path("docs/specs/training/003-b1-b3-lock/baseline-b1.json").read_bytes())
    code = prefix+f"BRIDGE = {data!r}\nCUT022 = {baseline['threshold']}\n"+Path(__file__).with_name("curve_070.py").read_text()
    compile(code,"curve.py","exec")
    meta.update(id="thomastedison/phisinglenai-learning-curve-070",
                title="PhisingLenAI Learning Curve 070",code_file="curve.py")
    meta["dataset_sources"] = ["thomastedison/phisinglenai-"+s for s in
                               ("scale-011","groups-070","root-020","lexical-006","phresh-dev","templates-065")]
    out.mkdir()
    (out/"curve.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
