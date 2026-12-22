"""Build the private 055 script from the locked 047 functions."""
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
    code = prefix+Path(__file__).with_name("study_055.py").read_text()
    compile(code,"study.py","exec")
    meta.update(id="thomastedison/phisinglenai-feature-study-055",
                title="PhisingLenAI Feature Study 055",code_file="study.py")
    out.mkdir(exist_ok=False)
    (out/"study.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
