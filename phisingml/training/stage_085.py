"""Package only frozen 083 estimators, pilot groups and axis identifiers."""
import ast
from hashlib import sha256
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import json

from .stage_083 import build as base83
from .report_083 import DIR, read, reconcile


def build(out, commit):
    if not re.fullmatch("[a-f0-9]{40}", commit):
        raise ValueError("use a full source commit")
    folds, _ = reconcile(DIR)
    cfg = read(DIR / "config083.json")
    manifest = read(DIR / "sha256.json")
    files = {"root083.joblib": cfg["root_sha"], "paired083.npz": cfg["paired_sha"],
             "cuts.json": manifest["files"]["cuts.json"], "pins.jsonl": cfg["pin_file_sha"]}
    refs = {key: (float(r["threshold"]), int(r["tp"]), int(r["fp"]), int(r["n"]))
            for key, r in folds.items()}
    info = Path("reports/kaggle-077/config077.json")
    assert sha256(info.read_bytes()).hexdigest() == read(info.with_name("sha256.json"))["files"][info.name]
    axes = read(info)["axes"]
    assert axes["revision"] == cfg["revision"] and axes["split"] == cfg["split_hash"]
    files["axes066.npy"] = axes["sha256"]
    with TemporaryDirectory() as tmp:
        folder = Path(tmp) / "old"
        base83(folder, cfg["commit"])
        raw = (folder / "train.py").read_bytes()
        meta = read(folder / "kernel-metadata.json")
    assert sha256(raw).hexdigest() == manifest["script_lf"]
    drop = {"cut", "tune83", "pool83", "fit_root83", "fit_fold83", "seal83", "verify83", "fold83",
            "run83", "prepare", "trial_weights", "candidates", "weights77"}
    nodes = [n for n in ast.parse(raw).body if not isinstance(n, (ast.With, ast.If)) and not
             (isinstance(n, ast.FunctionDef) and n.name in drop)]
    base = Path(__file__).parent
    nodes += [n for n in ast.parse((base / "paired_084.py").read_bytes()).body
              if isinstance(n, ast.FunctionDef) and n.name in ("counts84", "frozen84", "paired84")]
    code = "\n".join(ast.unparse(n) for n in nodes)
    code += f"\nEXPECT84={refs!r}\nFILES85={files!r}\nAXES85={axes!r}\nCOMMIT85={commit!r}\n"
    code += (base / "bias_085.py").read_text(encoding="utf-8")
    code += "\nwith threadpool_limits(limits=2):\n    run85()\n"
    compile(code, "audit.py", "exec")
    assert not any(isinstance(n, ast.Attribute) and n.attr.startswith("fit")
                   for n in ast.walk(ast.parse(code)))
    meta["dataset_sources"].remove("thomastedison/phisinglenai-scale-011")
    meta["dataset_sources"].append(axes["source"])
    meta.update(id="thomastedison/phisinglenai-root-bias-085",
                title="PhisingLenAI ROOT Bias 085", code_file="audit.py",
                kernel_sources=["thomastedison/phisinglenai-root-nested-083"])
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    out.mkdir(exist_ok=True)
    (out / "audit.py").write_bytes(code.encode())
    (out / "kernel-metadata.json").write_text(json.dumps(meta))


if __name__ == "__main__":
    build(Path(sys.argv[1]), sys.argv[2])
