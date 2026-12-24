"""Reproduce 072, then test content features only on the matched pilot folds."""
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_072 import build as previous
from phisingml.datasets.content_073 import BLOCKS


def build(out,manifest=Path("reports/kaggle-073/context073.json")):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        previous(base)
        code = (base/"audit.py").read_text()
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    expected = json.loads(Path("reports/kaggle-072/sha256.json").read_bytes())["script"]
    assert hashlib.sha256(code.replace("\n","\r\n").encode()).hexdigest()==expected
    info = json.loads(manifest.read_bytes())
    ref = json.loads(Path("reports/kaggle-059/dom059.json").read_bytes())
    assert list(info["blocks"].items())==list(BLOCKS.items())
    for key in ("revision","signature","shards","split"):
        assert info[key]==ref[key]
    study = Path(__file__).with_name("content_073.py").read_text()
    prefix,body = code.split("def run():")
    body = body.replace('spec="ea56cc4",replay="071"','spec="5b17add",replay="072"')
    body = body.replace('    cfg.update(seconds=', '    study73(y,merged,a,abc,full,raw,decisions,cfg)\n    cfg.update(seconds=')
    code = prefix+f"DATA73 = {info!r}\n"+study+"\n\ndef run():"+body
    assert code.count("study73(y,merged")==1
    compile(code,"content.py","exec")
    meta.update(id="thomastedison/phisinglenai-content-073",
                title="PhisingLenAI Content 073",code_file="content.py")
    meta["dataset_sources"].extend(["thomastedison/phisinglenai-context-073","thomastedison/phisinglenai-axes-066"])
    out.mkdir()
    (out/"content.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
