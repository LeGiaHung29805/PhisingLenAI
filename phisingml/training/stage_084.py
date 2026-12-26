"""Build an inference-only job from audited train code and archived manifests."""
import ast
import hashlib
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from .stage_080 import cached
from .stage_083 import build as base83
from .report_083 import DIR, read, reconcile


def evidence():
    folds, _ = reconcile(DIR)
    old = [r for r in cached("kaggle-077", "folds.csv") if r["arm"] == "ROOT"]
    old += [r for r in cached("kaggle-073", "folds.csv") if r["level"] == "pilot" and r["route"] == "B3"]
    refs = {(int(r["seed"]), int(r["fold"]), r["route"], "077"): r for r in old}
    assert len(refs) == 75 and not refs.keys() & folds.keys()
    refs.update(folds)
    expected = {key: (float(r["threshold"]), int(r["tp"]), int(r["fp"]), int(r["n"]))
                for key, r in refs.items()}
    previous, = [r for r in cached("kaggle-077", "history.csv") if r["arm"] == "ROOT"]
    cfg = read(DIR / "config083.json")
    files = read(DIR / "sha256.json")["files"]
    config = Path("reports/kaggle-077/config077.json")
    assert hashlib.sha256(config.read_bytes()).hexdigest() == read(config.with_name("sha256.json"))["files"][config.name]
    pins = {"ROOT077.joblib": previous["sha256"], "folds075.joblib": read(config)["b3"],
            "root083.joblib": cfg["root_sha"], "paired083.npz": cfg["paired_sha"],
            "cuts.json": files["cuts.json"], "pins.jsonl": cfg["pin_file_sha"]}
    return dict(EXPECT84=expected, FILES84=pins, CODE83=cfg["commit"])


def build(out, commit):
    if not re.fullmatch("[a-f0-9]{40}", commit):
        raise ValueError("use the full source commit")
    refs = evidence()
    with TemporaryDirectory() as tmp:
        base = Path(tmp) / "base"
        base83(base, refs["CODE83"])
        raw = (base / "train.py").read_bytes()
        meta = read(base / "kernel-metadata.json")
    assert hashlib.sha256(raw).hexdigest() == read(DIR / "sha256.json")["script_lf"]
    skip = {"pool83", "fit_root83", "fit_fold83", "seal83", "verify83", "fold83", "run83",
            "prepare", "trial_weights", "candidates", "weights77"}
    nodes = [n for n in ast.parse(raw).body
             if not isinstance(n, ast.With) and not (isinstance(n, ast.FunctionDef) and n.name in skip)]
    script = "\n".join(ast.unparse(n) for n in nodes) + "\n"
    script += "".join(f"{k} = {v!r}\n" for k, v in refs.items())
    script += f"COMMIT84 = {commit!r}\n"
    script += Path(__file__).with_name("paired_084.py").read_text(encoding="utf-8")
    script += "\nwith threadpool_limits(limits=2):\n    run84()\n"
    compile(script, "audit.py", "exec")
    assert not any(isinstance(n, ast.Attribute) and n.attr.startswith("fit")
                   for n in ast.walk(ast.parse(script)))
    meta["dataset_sources"].remove("thomastedison/phisinglenai-scale-011")
    meta.update(id="thomastedison/phisinglenai-root-paired-084",
                title="PhisingLenAI ROOT Paired 084", code_file="audit.py",
                kernel_sources=["thomastedison/phisinglenai-" + s for s in
                                ("root-https-077", "replay-075b", "root-nested-083")])
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    out.mkdir(exist_ok=True)
    (out / "audit.py").write_bytes(script.encode())
    (out / "kernel-metadata.json").write_text(json.dumps(meta))


if __name__ == "__main__":
    build(Path(sys.argv[1]), sys.argv[2])
