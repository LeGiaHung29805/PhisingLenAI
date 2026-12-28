"""Rebuild the pinned ROOT 083 runtime plus 093 timeline and 094 comparisons."""

import ast
import csv
from hashlib import sha256
import inspect
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from phisingml.datasets.prepare_059 import signature
from . import stage_083, temporal_093 as old
from .history_082 import read
from .leakage_guard import ROLES
from .stage_087 import pinned


def reference94():
    root = Path("reports/kaggle-093")

    def table(name):
        raw = (root / name).read_bytes()
        assert sha256(raw).hexdigest() == read(root / "sha256.json")["files"][name]
        return list(csv.DictReader(raw.decode().splitlines()))

    orders = {
        (int(z["seed"]), int(z["fold"]), z["role"]): z["order_sha"]
        for z in table("roles.csv")
        if z["arm"] == "OOO"
    }
    # Only the split and ordering fingerprints are included. Never stage prior decisions.
    prior = {}
    for z in table("folds.csv"):
        if z["arm"] == "OOO" and z["part"] == "held":
            key = int(z["seed"]), int(z["fold"])
            prior[key] = (z["split_sha256"], [orders[(*key, role)] for role in ROLES])
    assert len(prior) == 25 and len(orders) == 100
    path = Path("reports/kaggle-091/forward")
    data = (path / "folds.csv").read_bytes()
    assert sha256(data).hexdigest() == read(path / "sha256.json")["files"]["folds.csv"]
    timeline = {
        int(z["seed"]): z["split_sha256"]
        for z in csv.DictReader(data.decode().splitlines())
        if z["arm"] == "base" and z["part"] == "held"
    }
    assert len(timeline) == 5
    return prior, timeline


def build(out, commit):
    assert __debug__ and re.fullmatch("[a-f0-9]{40}", commit)
    root_cfg = pinned("083", "config083.json")
    ref = pinned("093", "config093.json")
    assert all(
        root_cfg[k] == ref[k]
        for k in ("revision", "split_hash", "seeds", "cat_params", "budget_per_mille", "platt")
    )
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "job"
        stage_083.build(path, root_cfg["commit"])
        src = (path / "train.py").read_bytes()
        meta = read(path / "kernel-metadata.json")
    assert sha256(src).hexdigest() == read(Path("reports/kaggle-083/sha256.json"))["script_lf"]
    source = src.decode().split("def run83():")[0]
    assert "def fit_root83(" in source and "def run83(" not in source
    # The standalone 083 script includes a guarded branch for package imports.
    head, tail = source.split('if "CFG" not in globals():')
    source = head + "BUDGET83 =" + tail.split("BUDGET83 =", 1)[1]
    orders, timeline = reference94()
    axes = pinned("077", "config077.json")["axes"]
    raw = ref["input_sha"]
    assert raw["axes066.npy"] == axes["sha256"]
    values = dict(
        RUN94=commit,
        SPEC="8226bc61754fb78c8d1b77a31bbbfdb591072784",
        VERSIONS=tuple(ref["versions"]),
        ROOT_POOL=root_cfg["pool"],
        OLD93=orders,
        PRIOR91=timeline,
        AXES=axes,
        BASE_FILES=raw,
        INPUT94=raw,
    )
    funcs = (
        signature,
        old.group_order93,
        old.inputs93,
        old.forward91,
        old.proof93,
        old.membership93,
        old.slices93,
        old.persist93,
        old.changes88,
        old.boot88,
    )
    chunks = [source, *[f"{k}={v!r}" for k, v in values.items()]]
    chunks.extend(inspect.getsource(fn) for fn in funcs)
    code = Path(__file__).with_name("url_structure_094.py").read_text(encoding="utf-8")
    chunks.append(code.split('if "RUN94" not in globals():')[0])
    chunks.append("MASKS94 =" + code.split("MASKS94 =", 1)[1])
    chunks.append("with threadpool_limits(limits=2):\n    run94()")
    script = "\n".join(chunks) + "\n"
    compile(script, "train.py", "exec")
    assert not any(isinstance(n, ast.ImportFrom) and n.level for n in ast.walk(ast.parse(script)))
    meta.update(id="thomastedison/phisinglenai-url-structure-094", title="PhisingLenAI URL Structure 094")
    meta["dataset_sources"].append("thomastedison/phisinglenai-axes-066")
    assert meta["is_private"] and not (
        meta["enable_gpu"] or meta["enable_internet"] or meta["kernel_sources"]
    )
    out.mkdir()
    (out / "train.py").write_bytes(script.encode())
    (out / "kernel-metadata.json").write_text(json.dumps(meta))


if __name__ == "__main__":
    build(Path(sys.argv[1]), sys.argv[2])
