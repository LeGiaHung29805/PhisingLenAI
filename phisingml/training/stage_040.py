"""Assemble 040 with the 039 train-only readers and immutable matrix checks."""
import json
from pathlib import Path
import sys

from phisingml.training import stage_039


def build(out):
    stage_039.build(out)
    path = out/"audit.py"
    readers, marker, _ = path.read_text().partition("    summaries,profiles = [],[]")
    assert marker
    hashes = json.loads(Path("reports/kaggle-039/overlap.json").read_bytes())["outputs"]
    previous = json.loads(Path("reports/kaggle-032/hyperparameters.json").read_bytes())
    params = {k:previous[k] for k in ("svm","forest")}
    code = readers + "    return frame,sources,ref\n\n"
    code += f"OUTPUTS = {hashes!r}\nPARAMS = {params!r}\n"
    code += Path("phisingml/training/train_040.py").read_text()
    compile(code,"audit.py","exec")
    path.write_text(code)
    path = out/"kernel-metadata.json"
    meta = json.loads(path.read_bytes())
    meta.update(id="thomastedison/phisinglenai-hostname-040",title="PhisingLenAI Hostname 040",
                kernel_sources=["thomastedison/phisinglenai-hostname-039"])
    path.write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
