"""Run 032 FULL with fold-local coverage diagnostics."""
import json
from pathlib import Path
import sys

from phisingml.training.stage_032 import build as stage_weights


def build(out):
    stage_weights(out)
    path = out/"train.py"
    code = path.read_text()
    audit = Path("phisingml/training/audit_030.py").read_text()
    names = audit[audit.index("NAMES ="):audit.index("def transformed")]
    diagnostic = Path("phisingml/training/audit_035.py").read_text()
    changes = [
        ('run="032"', 'run="035"'),
        ('FACTORS = {"FULL":3, "UNIFORM":1}', 'FACTORS = {"FULL":3}'),
        ('def study(', names+diagnostic+'\n\ndef study('),
        ('store = dict(control={},weights={},rows=[])',
         'store = dict(control={},weights={},rows=[],coverage=[])'),
        ('        log("FOLD",f)', '''        coverage035(store,f,fit,held,models,y,g,raw,old,new,
                    decisions["primary"][METHODS.index("AVG"),held])
        log("FOLD",f)'''),
        ('    pd.DataFrame(store["rows"])', '''    pd.DataFrame(store["coverage"]).to_csv("coverage.csv",index=False)
    pd.DataFrame(store["rows"])''')]
    for old,new in changes:
        assert code.count(old)==1,old
        code = code.replace(old,new)
    compile(code,"train.py","exec")
    path.write_text(code)
    file = out/"kernel-metadata.json"
    meta = json.loads(file.read_bytes())
    meta.update(id="thomastedison/phisinglenai-b1-coverage-035",title="PhisingLenAI B1 Coverage 035")
    file.write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
