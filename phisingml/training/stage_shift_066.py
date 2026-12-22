"""Stage only the paired experiments, reusing the 065 group definition."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_065 import build as previous


def build(out):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        previous(base)
        prefix,rest = (base/"templates.py").read_text().split("def run():")
        assert "study65(" in rest
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    data = json.loads(Path("reports/kaggle-066/html/axes066.json").read_bytes())
    reference = json.loads(Path("reports/kaggle-059/dom059.json").read_bytes())
    for key in ("revision","split","signature"):
        assert data[key]==reference[key]
    code = prefix+f"AXES = {data!r}\n"+Path(__file__).with_name("shift_066.py").read_text()
    compile(code,"shift.py","exec")
    meta.update(id="thomastedison/phisinglenai-html-shift-066",
                title="PhisingLenAI HTML Shift 066",code_file="shift.py")
    meta["dataset_sources"].append(data["source"])
    out.mkdir()
    (out/"shift.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
