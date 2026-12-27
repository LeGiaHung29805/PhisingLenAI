"""Assemble the offline Kaggle audit using only locked, label-free readers."""
import ast
from hashlib import sha256
import inspect
import json
from pathlib import Path
import re
import sys

from phisingml.datasets import features_087, prepare_087
from phisingml.datasets.prepare_059 import signature
from . import templates_065
from .history_082 import read


def pinned(folder, filename):
    path = Path("reports")/("kaggle-"+folder)
    data = (path/filename).read_bytes()
    assert sha256(data).hexdigest() == read(path/"sha256.json")["files"][filename]
    return read(path/filename)


def build(out, commit, manifest=Path("reports/kaggle-087/fields087.json")):
    assert __debug__ and re.fullmatch("[a-f0-9]{40}",commit)
    info = read(manifest)
    partitions = pinned("065","templates065.json")
    bridge = pinned("070","groups070.json")
    axes = pinned("077","config077.json")["axes"]
    base = read(Path("reports/kaggle-022/hyperparameters.json"))["pilot"]["phresh005.parquet"]
    assert base == "b2df0064f9d42a60ad432edaa629db6dd70e9a552631d25b57414cfa946e8988"
    for k in ("revision","signature"):
        assert info[k] == partitions[k] == bridge[k] == axes[k]
    assert info["split"] == partitions["split"] == axes["split"] and info["shards"] == partitions["shards"]
    assert info["ids"] == list(features_087.IDS) and info["shape"] == [10889,67]
    assert info["source"] == "thomastedison/phisinglenai-fields-087"
    for name, module in (("extractor",features_087),("packager",prepare_087)):
        assert info[name] == sha256(Path(module.__file__).read_bytes()).hexdigest()
    lock = dict(INFO=info, PARTITIONS=partitions, BRIDGE=bridge, AXES=axes, COMMIT=commit, BASE_SHA=base)
    contract = "\n".join(f"{k}={v!r}" for k,v in lock.items())
    contract += "\n" + "\n".join(inspect.getsource(f) for f in (
        signature,prepare_087.bind87,templates_065.partitions65,templates_065.combined_groups))
    code = Path(__file__).with_name("inventory_087.py").read_text(encoding="utf-8")
    code = code.replace("# CONTRACT",contract).replace("verified(","checked87(")+"\nrun87()\n"
    compile(code,"audit.py","exec")
    assert not any(isinstance(n,ast.Attribute) and n.attr.startswith("fit") for n in ast.walk(ast.parse(code)))
    meta = dict(id="thomastedison/phisinglenai-feature-audit-087",title="PhisingLenAI Feature Audit 087",
                language="python",kernel_type="script",code_file="audit.py",is_private=True,
                enable_gpu=False,enable_internet=False,kernel_sources=[],
                dataset_sources=["thomastedison/phisinglenai-"+s for s in (
                    "phresh-dev","templates-065","groups-070","axes-066","fields-087")])
    out.mkdir()
    (out/"audit.py").write_bytes(code.encode("utf-8"))
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__ == "__main__":
    build(Path(sys.argv[1]),sys.argv[2])