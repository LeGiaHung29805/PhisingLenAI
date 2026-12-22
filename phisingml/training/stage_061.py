"""Build 061 from the verified 060 input and model contract."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_060 import build as previous


def build(out):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        previous(base)
        source = (base/"ablation.py").read_text()
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    assert source.count("def run():")==1
    prefix = source[:source.index("FORM = tuple")]+source[source.index("def select("):source.index("def run():")]
    code = prefix + Path(__file__).with_name("navigation_061.py").read_text()
    compile(code,"navigation.py","exec")
    meta.update(id="thomastedison/phisinglenai-navigation-061",
                title="PhisingLenAI Navigation 061",code_file="navigation.py")
    out.mkdir(exist_ok=False)
    (out/"navigation.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
