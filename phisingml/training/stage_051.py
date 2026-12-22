"""Build the private 051-052 script from the locked 050 functions."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_050 import build as previous


def build(out):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        previous(base)
        source = (base/"persistent.py").read_text()
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    assert source.count("def explain(")==1
    code = source.split("def explain(")[0]+Path(__file__).with_name("missed_051.py").read_text()
    compile(code,"persistent.py","exec")
    meta.update(id="thomastedison/phisinglenai-missed-audit-051",
                title="PhisingLenAI Missed Audit 051",code_file="persistent.py")
    out.mkdir(exist_ok=False)
    (out/"persistent.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
