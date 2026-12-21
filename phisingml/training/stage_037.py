"""Build a private audit job with only the preregistered development inputs."""
import csv
import json
from pathlib import Path
import sys


def build(out):
    out.mkdir(exist_ok=False)
    root = Path("reports/kaggle-037")
    rows = list(csv.DictReader((root/"development.csv").read_text(encoding="utf8").splitlines()))
    assert len(rows)==6 and all(r["role"]=="development" and r["approved"]=="0" for r in rows)
    web = Path("src/phisinglenai/features/web.py").read_text(encoding="utf8")
    with (root/"files.csv").open() as f:
        hashes = {r["file"]:r["sha256"] for r in csv.DictReader(f)}
    assert len(hashes)==16
    source = json.loads(Path("reports/source-024.json").read_bytes())
    patch = Path("phisingml/datasets/patch_020.py").read_text()
    helpers = ("HASHES = "+repr(hashes)+"\nSOURCE = "+repr(source)+"\n"
               +web[web.index("BRANDS ="):web.index("NUMBERS =")]
               +web[web.index("def normalize("):web.index("def resource_domain(")]
               +patch[patch.index("def fingerprints("):patch.index("def export(")])
    script = Path("phisingml/datasets/audit_037.py").read_text(encoding="utf8").replace("# STATIC_HELPERS",helpers)
    compile(script,"audit.py","exec")
    (out/"audit.py").write_text(script)
    meta = dict(id="thomastedison/phisinglenai-data-037",title="PhisingLenAI Data 037",language="python",
                code_file="audit.py",kernel_type="script",is_private=True,enable_gpu=False,enable_internet=False,
                dataset_sources=[r["ref"] for r in rows])
    meta["dataset_sources"].append("thomastedison/phisinglenai-audit-labels-024")
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
