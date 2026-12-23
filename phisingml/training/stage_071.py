"""Build an offline Kaggle job using the frozen 070 inputs and numerical HTML package."""
import csv
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_070 import build as previous


def build(out,manifest=Path("reports/kaggle-071/html071.json")):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        previous(base)
        source = (base/"curve.py").read_text()
        expected = json.loads(Path("reports/kaggle-070/sha256.json").read_bytes())["script"]
        assert hashlib.sha256(source.replace("\n","\r\n").encode()).hexdigest()==expected
        prefix,rest = source.split("def run():")
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    data = json.loads(manifest.read_bytes())
    reference = json.loads(Path("reports/scale-011.json").read_bytes())
    for key in ("revision","extractor"):
        assert data[key]==reference[key]
    rows = csv.DictReader(Path("reports/kaggle-070/fits.csv").read_text().splitlines())
    row, = [r for r in rows if r["study"]=="transfer" and r["level"]=="full"]
    code = prefix+f"HTML71 = {data!r}\nPOOL_SHA = {row['sha256']!r}\n"
    code += Path(__file__).with_name("html_scale_071.py").read_text()
    compile(code,"html_scale.py","exec")
    meta.update(id="thomastedison/phisinglenai-html-scale-071",
                title="PhisingLenAI HTML Scale 071",code_file="html_scale.py")
    meta["dataset_sources"].append("thomastedison/phisinglenai-html-071")
    out.mkdir()
    (out/"html_scale.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
