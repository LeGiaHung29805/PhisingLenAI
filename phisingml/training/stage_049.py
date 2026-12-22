"""Build the private 049 script from the locked 048 functions."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_048 import build as previous


def build(out):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        previous(base)
        source = (base/"diagnosis.py").read_text()
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    assert source.count("def concentration(")==1
    prefix = source.split("def concentration(")[0]
    code = prefix+Path(__file__).with_name("median_049.py").read_text()
    compile(code,"median.py","exec")
    meta.update(id="thomastedison/phisinglenai-bootstrap-median-049",
                title="PhisingLenAI Bootstrap Median 049",code_file="median.py")
    out.mkdir(exist_ok=False)
    (out/"median.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
