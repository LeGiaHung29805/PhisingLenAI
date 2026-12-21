"""Stage a FULL-only 032 replay with 030 paired protocol inputs."""
import json
from pathlib import Path
import sys

from phisingml.training.stage_032 import build as stage_weights


def build(out):
    stage_weights(out)
    path = out/"train.py"
    code = path.read_text()
    protocol = json.loads(Path("reports/protocol-030.json").read_bytes())
    audit = Path("phisingml/training/audit_030.py").read_text()
    pairs = audit[audit.index("def protocol_pairs"):audit.index("def perturb")]
    diagnostic = Path("phisingml/training/audit_033.py").read_text()
    changes = [
        ('run="032"', 'run="033"'),
        ('FACTORS = {"FULL":3, "UNIFORM":1}', 'FACTORS = {"FULL":3}'),
        ('def study(', 'PROTOCOL = '+repr(protocol)+'\n'+pairs+diagnostic+'\n\ndef study('),
        ('store = dict(control={},weights={},rows=[])',
         'store = dict(control={},weights={},rows=[],diagnostics=[],alt=protocol_pairs(old,raw))'),
        ('config.update(variants=FACTORS', 'config.update(protocol=PROTOCOL,variants=FACTORS'),
        ('        log("FOLD",f)', '''        diagnose(store,f,fit,held,models,frozen,zh,y,g,raw,old,new,
                 decisions["primary"][METHODS.index("AVG"),held])
        log("FOLD",f)'''),
        ('    pd.DataFrame(store["rows"])', '''    diag = pd.DataFrame(store["diagnostics"])
    totals = diag[diag.part=="all"].groupby(["target","label"]).errors.sum()
    assert totals["https_other",1]==1540 and totals["http_root",0]==189
    diag.to_csv("diagnostics.csv",index=False)
    pd.DataFrame(store["rows"])''')]
    for old,new in changes:
        assert code.count(old)==1,old
        code = code.replace(old,new)
    compile(code,"train.py","exec")
    path.write_text(code)
    file = out/"kernel-metadata.json"
    meta = json.loads(file.read_bytes())
    meta.update(id="thomastedison/phisinglenai-b1-errors-033",title="PhisingLenAI B1 Errors 033")
    meta["dataset_sources"].append("thomastedison/phisinglenai-protocol-030")
    file.write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
