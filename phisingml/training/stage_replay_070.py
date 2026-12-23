"""Separate locked artifact replay and refit drift audit, without threshold selection."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_070 import build as previous


def build(out):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        previous(base)
        source = (base/"curve.py").read_text().split("def run():")[0]
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    anchor = json.loads(Path("docs/specs/training/003-b1-b3-lock/baseline-b1.json").read_bytes())
    code = source+f"ANCHOR = {anchor!r}\n"+Path(__file__).with_name("replay_070.py").read_text()
    compile(code,"replay.py","exec")
    meta.update(id="thomastedison/phisinglenai-replay-070",title="PhisingLenAI Replay 070",
                kernel_sources=[anchor["kernel"]],code_file="replay.py")
    out.mkdir()
    (out/"replay.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
