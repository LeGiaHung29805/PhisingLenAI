"""Create a private B3-only Kaggle script from code and train-only data contracts."""
import ast
import csv
from hashlib import sha256
import inspect
import json
from pathlib import Path
import re
import sys

from phisingml.datasets.prepare_059 import signature
from . import audit_081, fusion_046, nested_083, templates_065
from .forward_091 import forward91
from .history_082 import read
from .matrix_088 import changes88, boot88
from .stage_087 import pinned


def build(out,commit):
    assert __debug__ and re.fullmatch("[0-9a-f]{40}",commit)
    ref = pinned("091","config.json")
    info = pinned("065","templates065.json")
    bridge = pinned("070","groups070.json")
    axes = pinned("077","config077.json")["axes"]
    for k in ("revision","signature"):
        assert info[k]==bridge[k]==axes[k]
    assert info["revision"]==ref["revision"] and info["split"]==ref["split_hash"]==axes["split"]
    assert ref["budget_per_mille"]==15 and ref["seeds"]==[47,147,247,347,447]
    pilot = read(Path("reports/kaggle-022/hyperparameters.json"))["pilot"]
    files = {k:pilot[k] for k in ("phresh005.parquet","intl-keys.npz")}
    assert files=={"phresh005.parquet":"b2df0064f9d42a60ad432edaa629db6dd70e9a552631d25b57414cfa946e8988",
                   "intl-keys.npz":"d79c4d50c0ebb4a9a3463cf3753cf690822556118f8e52ae4c9366e97fee660b"}
    folder = Path("reports/kaggle-091/forward")
    content = (folder/"folds.csv").read_bytes()
    assert sha256(content).hexdigest()==read(folder/"sha256.json")["files"]["folds.csv"]
    prior = {int(x["seed"]):x["split_sha256"] for x in csv.DictReader(content.decode().splitlines())
             if x["arm"]=="base" and x["part"]=="held"}
    assert sorted(prior)==ref["seeds"]
    config = dict(RUN93=commit,SPEC="8a126059753e0a448ea75b6c2a956c0fe5246aa9",INFO=info,
                  PARTITIONS=info,BRIDGE=bridge,AXES=axes,BASE_FILES=files,REFERENCE=prior,
                  SEEDS=ref["seeds"],CB=ref["cat_params"],PLATT=ref["platt"],BUDGET83=15,
                  VERSIONS=tuple(ref[k] for k in ("sklearn","catboost","numpy")))
    root = Path(__file__).parent
    funcs = (signature,templates_065.partitions65,templates_065.combined_groups,forward91,
             audit_081.cross81,nested_083.limit83,nested_083.stats83,nested_083.logits83,
             fusion_046.cut,changes88,boot88)
    lines = [f"{k}={v!r}" for k,v in config.items()]
    lines += ["import hashlib", (root/"leakage_guard.py").read_text(encoding="utf-8")]
    lines += [inspect.getsource(f) for f in funcs]
    code = (root/"temporal_093.py").read_text(encoding="utf-8")
    a,b = code.split('if "RUN93" not in globals():')
    lines.extend((a,'ARMS = '+b.split('ARMS = ',1)[1],"with threadpool_limits(limits=2):\n    run93()"))
    src = "\n".join(lines)+"\n"
    compile(src,"train.py","exec")
    assert not any(isinstance(n, ast.ImportFrom) and n.level for n in ast.walk(ast.parse(src)))
    meta = dict(id="thomastedison/phisinglenai-temporal-controls-093",
                title="PhisingLenAI Temporal Controls 093",language="python",kernel_type="script",
                code_file="train.py",is_private=True,enable_gpu=False,enable_internet=False,kernel_sources=[],
                dataset_sources=["thomastedison/phisinglenai-"+name for name in
                                 ("phresh-dev","lexical-006","templates-065","groups-070","axes-066")])
    out.mkdir()
    (out/"kernel-metadata.json").write_text(json.dumps(meta))
    (out/"train.py").write_bytes(src.encode("utf-8"))


if __name__=="__main__":
    build(Path(sys.argv[1]),sys.argv[2])
