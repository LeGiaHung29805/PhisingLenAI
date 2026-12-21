"""Build a standalone private Kaggle audit from the verified 038 readers."""
import json
from pathlib import Path
import sys

from phisingml.training import stage_038


def build(out):
    stage_038.build(out)
    path = out/"audit.py"
    readers, marker, _ = path.read_text().partition("def profiles(")
    assert marker
    manifest = json.loads(Path("reports/host-039.json").read_bytes())
    body = Path("phisingml/datasets/audit_039.py").read_text()
    script = readers + f"HOST = {manifest!r}\n" + body
    compile(script,"audit.py","exec")
    path.write_text(script)
    path = out/"kernel-metadata.json"
    meta = json.loads(path.read_bytes())
    meta.update(id="thomastedison/phisinglenai-hostname-039",title="PhisingLenAI Hostname 039")
    meta["dataset_sources"].append("thomastedison/phisinglenai-host-039")
    path.write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
