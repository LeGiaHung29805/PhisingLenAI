"""Stage the locked FULL job with isolated sampling-batch diagnostics."""
import json
from pathlib import Path
import sys

from phisingml.training.stage_035 import build as stage_full


def build(out):
    stage_full(out)
    path = out/"train.py"
    code = path.read_text()
    folder = Path("phisingml/training")
    source = json.loads(Path("reports/source-024.json").read_bytes())
    audit = (folder/"train_024.py").read_text()
    diagnostic = (folder/"audit_036.py").read_text()
    helpers = audit[audit.index("def label_audit"):audit.index("def curves")]
    changes = [
        ('run="035"', 'run="036",source=SOURCE,probe_config=PROBE'),
        ('def study(', 'SOURCE = '+repr(source)+'\n'+helpers+diagnostic+'\n\ndef study('),
        ('store = dict(control={},weights={},rows=[],coverage=[])',
         'store = dict(control={},weights={},rows=[],coverage=[],cohort=cohort036(),probe=np.full(len(y),np.nan),folds=[])'),
        ('        log("FOLD",f)', '        probe036(store,f,fit,held,raw,y)\n        log("FOLD",f)'),
        ('    pd.DataFrame(store["coverage"])','    report036(store,raw,y,g,old)\n    pd.DataFrame(store["coverage"])')]
    for old,new in changes:
        assert code.count(old)==1,old
        code = code.replace(old,new)
    compile(code,"train.py","exec")
    path.write_text(code)
    file = out/"kernel-metadata.json"
    meta = json.loads(file.read_bytes())
    meta.update(id="thomastedison/phisinglenai-b1-bias-036",title="PhisingLenAI B1 Bias 036")
    meta["dataset_sources"].append("thomastedison/phisinglenai-audit-labels-024")
    file.write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
