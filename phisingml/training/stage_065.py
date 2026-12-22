"""Build the private template audit with immutable 064 replay."""
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_064 import build as previous


def build(out,manifest=Path("reports/kaggle-065/templates065.json")):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        previous(base)
        source = (base/"misses.py").read_text()
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    data = json.loads(manifest.read_bytes())
    reference = json.loads(Path("reports/kaggle-059/dom059.json").read_bytes())
    for key in ("revision","split","signature","shards"):
        assert data[key]==reference[key]
    extractor = Path("phisingml/datasets/prepare_065.py").read_text()
    # The original Windows here-string has LF internally and a CRLF terminator.
    versions = (extractor,extractor.replace("\n","\r\n"),extractor.rstrip("\n")+"\r\n")
    assert data["extractor"] in {hashlib.sha256(v.encode()).hexdigest() for v in versions}
    code = Path(__file__).with_name("templates_065.py").read_text()
    replacements = {
        "def run():":f"PARTITIONS = {data!r}\n"+code+"\n\ndef run():",
        'spec="6dde2fb"':'spec="ad0c29c",partitions=PARTITIONS',
        "    summary,profiles,patterns,dist = ": """    contrasts65(g,sets,st,measures,partitions65(full,x))
    summary,profiles,patterns,dist = """,
        "    misses,repeated = cohorts":"""    study65(y,g,full,text,a,abc,pred)
    misses,repeated = cohorts""",
    }
    for old,new in replacements.items():
        assert source.count(old)==1,old
        source = source.replace(old,new)
    compile(source,"templates.py","exec")
    meta.update(id="thomastedison/phisinglenai-template-audit-065",
                title="PhisingLenAI Template Audit 065",code_file="templates.py")
    meta["dataset_sources"].append("thomastedison/phisinglenai-templates-065")
    out.mkdir(exist_ok=False)
    (out/"templates.py").write_text(source)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
