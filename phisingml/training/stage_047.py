"""Package only the fixed-model path of 046 and the registered 047 experiment."""
import ast
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_046 import build as previous


def build(out):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"source"
        previous(base)
        tree = ast.parse((base/"fusion.py").read_text())
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    run, = [x for x in tree.body if getattr(x,"name",None)=="run"]
    pair, = [x for x in run.body if getattr(x,"name",None)=="fit_pair"]
    # Preserve 046 fit logic, passing the former closure variables explicitly.
    pair.args.args.extend(ast.arg(arg=n) for n in "y full text a abc k history".split())
    omit = {"run","folds","combine","decide","compare","outcomes"}
    tree.body = [x for x in tree.body if not isinstance(x,ast.If)
                 and getattr(x,"name",None) not in omit
                 and not (isinstance(x,ast.Assign) and ast.unparse(x.targets[0])=="WEIGHTS")]
    tree.body.append(pair)
    code = ast.unparse(tree)+"\n"+Path(__file__).with_name("stability_047.py").read_text()
    compile(code,"stability.py","exec")
    meta.update(id="thomastedison/phisinglenai-fusion-stability-047",
                title="PhisingLenAI Fusion Stability 047",code_file="stability.py")
    out.mkdir(exist_ok=False)
    (out/"stability.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
