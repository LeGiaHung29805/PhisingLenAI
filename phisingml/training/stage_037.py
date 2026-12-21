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
    helpers = next(line for line in web.splitlines() if line.startswith("RISK ="))+"\n"+web[web.index("def normalize("):web.index("def entropy(")]
    script = Path("phisingml/datasets/audit_037.py").read_text(encoding="utf8").replace("# STATIC_HELPERS",helpers)
    compile(script,"audit.py","exec")
    (out/"audit.py").write_text(script)
    meta = dict(id="thomastedison/phisinglenai-data-037",title="PhisingLenAI Data 037",language="python",
                code_file="audit.py",kernel_type="script",is_private=True,enable_gpu=False,enable_internet=False,
                dataset_sources=[r["ref"] for r in rows])
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
