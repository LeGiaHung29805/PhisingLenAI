"""Assemble static 038 audit using pinned feature contracts."""
import ast
import hashlib
import json
from pathlib import Path
import sys


def build(out):
    out.mkdir(exist_ok=False)
    folder = Path("phisingml/training")
    data = Path("phisingml/datasets")
    read = lambda path: json.loads(Path(path).read_bytes())
    schema = read("docs/specs/training/003-b1-b3-lock/features.json")
    for name,sha in schema["sha256"].items():
        raw = (Path("src/phisinglenai/features")/name).read_bytes().replace(b"\r\n",b"\n")
        assert hashlib.sha256(raw).hexdigest()==sha
    names = read("src/phisinglenai/features/schema.json")
    assert names==sum(schema["groups"].values(),[])
    tree = ast.parse((folder/"kaggle_006.py").read_text())
    pilot = ast.literal_eval(next(n.value for n in tree.body if isinstance(n,ast.Assign) and n.targets[0].id=="HASHES"))
    scale = read("reports/scale-011.json")
    lock = {k:scale["hashes"][k] for k in ("split011.npz","numeric011.npy","lex011.npz")}
    root = {k:v for k,v in read("reports/root-020.json")["hashes"].items() if k.startswith("dev020")}
    channels = read("reports/channels-026.json")
    cfg = dict(NAMES=names,PILOT=pilot,LOCK={"hashes":lock},ROOT={"hashes":root},CHANNELS=channels,
               HASHES={**pilot,**lock,**root,**channels["hashes"]},CONTENT=read("reports/kaggle-038/content.json"))
    code = [f"{key} = {value!r}" for key,value in cfg.items()]
    for path,functions in [(folder/"scale_011.py","digest checked load_inputs"),
                           (folder/"evaluate_017.py","verified"),(data/"patch_020.py","fingerprints"),
                           (folder/"train_020.py","patches apply_patch"),(folder/"train_026.py","mapping remap")]:
        src = path.read_text()
        code.extend(ast.get_source_segment(src,n) for n in ast.parse(src).body
                    if isinstance(n,ast.FunctionDef) and n.name in functions.split())
    script = (data/"audit_038.py").read_text().replace("# CONTRACT","\n\n".join(code))
    compile(script,"audit.py","exec")
    (out/"audit.py").write_text(script)
    meta = dict(id="thomastedison/phisinglenai-compatibility-038",title="PhisingLenAI Compatibility 038",
                code_file="audit.py",language="python",kernel_type="script",is_private=True,
                enable_internet=False,enable_gpu=False,dataset_sources=["thomastedison/phisinglenai-"+k
                for k in ("vn-dev","phresh-dev","lexical-006","scale-011","root-020","channels-026")])
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
