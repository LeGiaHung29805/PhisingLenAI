"""Build 062 from the verified 061 input and model contract."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_061 import build as previous


def build(out):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        previous(base)
        source = (base/"navigation.py").read_text()
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    assert source.count("def run():")==1
    prefix = source[:source.index("def design(")]+source[source.index("def changes("):source.index("def run():")]
    code = prefix + Path(__file__).with_name("links_062.py").read_text()
    compile(code,"navigation.py","exec")
    meta.update(id="thomastedison/phisinglenai-link-bins-062",
                title="PhisingLenAI Link Bins 062",code_file="navigation.py")
    out.mkdir(exist_ok=False)
    (out/"navigation.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
