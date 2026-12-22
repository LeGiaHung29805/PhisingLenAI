"""Build the private 048 script from the locked 047 functions."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_047 import build as previous


def build(out):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        previous(base)
        source = (base/"stability.py").read_text()
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    assert source.count("def run():")==1
    prefix = source.split("def run():")[0].replace("BUDGETS = (15,20)","BUDGETS = (15,)")
    code = prefix+Path(__file__).with_name("diagnosis_048.py").read_text()
    compile(code,"diagnosis.py","exec")
    meta.update(id="thomastedison/phisinglenai-fpr-diagnosis-048",
                title="PhisingLenAI FPR Diagnosis 048",code_file="diagnosis.py")
    out.mkdir(exist_ok=False)
    (out/"diagnosis.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
