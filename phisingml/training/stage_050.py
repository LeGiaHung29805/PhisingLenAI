"""Build the private 050 script from the locked 047 functions."""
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
    assert prefix.count("return z\n")==1
    prefix = prefix.replace("return z\n","return z, cb, b3\n")
    names = json.loads(Path("src/phisinglenai/features/schema.json").read_bytes())
    code = prefix+f"NAMES = {names!r}\n"+Path(__file__).with_name("persistent_050.py").read_text()
    compile(code,"persistent.py","exec")
    meta.update(id="thomastedison/phisinglenai-persistent-fp-050",
                title="PhisingLenAI Persistent FP 050",code_file="persistent.py")
    out.mkdir(exist_ok=False)
    (out/"persistent.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
