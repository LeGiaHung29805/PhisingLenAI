"""Replay 062 exactly on three registered arms and audit held predictions."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_062 import build as previous


def build(out):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        previous(base)
        source = (base/"navigation.py").read_text()
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    audit = Path(__file__).with_name("diagnose_063.py").read_text()
    replacements = {
        "def run():":audit+"\n\n\nBLOCKS = {k:BLOCKS[k] for k in ('add_usable_links','bin_split')}\n\ndef run():",
        'spec="f5a3939"':'spec="e0a1492"',
        "    misses,repeated = cohorts":"    audit(y,g,full,cell,abc,dom,pred)\n    misses,repeated = cohorts",
    }
    for old,new in replacements.items():
        assert source.count(old)==1
        source = source.replace(old,new)
    compile(source,"diagnosis.py","exec")
    meta.update(id="thomastedison/phisinglenai-link-diagnosis-063",
                title="PhisingLenAI Link Diagnosis 063",code_file="diagnosis.py")
    out.mkdir(exist_ok=False)
    (out/"diagnosis.py").write_text(source)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
