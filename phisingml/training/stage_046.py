"""Build pilot-only replay, with nested group splits."""
import ast
import json
from pathlib import Path
import sys


def build(out):
    out.mkdir(exist_ok=False)
    folder = Path("phisingml/training")
    cfg = json.loads(Path("reports/kaggle-022/hyperparameters.json").read_bytes())
    baseline = json.loads(Path("docs/specs/training/003-b1-b3-lock/baseline-b1.json").read_bytes())
    assert cfg["bundle_sha256"]==baseline["sha256"] and cfg["thresholds"]["b1"]==baseline["threshold"]
    assert cfg["lock"]["hashes"]["split011.npz"]==baseline["split_sha"]
    selected = {k:cfg[k] for k in ("lock","pilot","pilot_split","svm","forest","sklearn",
                                   "catboost","bundle_sha256","normalization")}
    snippets = [f"CFG = {selected!r}",'LOCK,PILOT,ROOT = CFG["lock"],CFG["pilot"],CFG["normalization"]']
    for file,names in [(folder/"scale_011.py","digest margins"),
                        (folder/"train_021.py","trial_weights"),
                        (folder/"train_022.py","candidates"),
                        (folder/"train_023.py","prepare"),
                        (folder/"evaluate_017.py","verified"),
                        (folder/"train_020.py","patches apply_patch"),
                        (Path("phisingml/datasets/patch_020.py"),"fingerprints"),
                        (folder/"paired_045.py","compare outcomes")]:
        src = file.read_text()
        funcs = [ast.get_source_segment(src,f) for f in ast.parse(src).body
                 if isinstance(f,ast.FunctionDef) and f.name in names.split()]
        assert len(funcs)==len(names.split())
        snippets.extend(funcs)
    code = (folder/"fusion_046.py").read_text().replace("# CONTRACT","\n\n".join(snippets))
    compile(code,"fusion.py","exec")
    (out/"fusion.py").write_text(code)
    meta = dict(id="thomastedison/phisinglenai-score-fusion-046",title="PhisingLenAI Score Fusion 046",
                language="python",kernel_type="script",code_file="fusion.py",
                is_private=True,enable_gpu=False,enable_internet=False,
                kernel_sources=[],
                dataset_sources=["thomastedison/phisinglenai-"+s for s in
                                 ("lexical-006","phresh-dev","root-020")])
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
