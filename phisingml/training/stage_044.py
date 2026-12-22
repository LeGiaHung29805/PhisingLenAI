"""Extend the unchanged 043 replay with fit-local support and paired masking."""
import json
from pathlib import Path
import sys

from phisingml.training import stage_043


def build(out):
    stage_043.build(out)
    path = out/"train.py"
    code = path.read_text()
    suffix = json.loads(Path("reports/suffix-044.json").read_bytes())
    audit = Path("phisingml/training/audit_044.py").read_text()
    edits = [
        ('run="043"', 'run="044"'),
        ('def study(',audit+f'\nSUFFIX = {suffix!r}\n\ndef study('),
        ('    config.update(variants=FACTORS', '''    store.update(suffix=load044(old,new,raw),impact=[],support=[],contrast=[])
    config.update(suffix=SUFFIX,variants=FACTORS'''),
        ('        log("FOLD",f)', '''        sensitivity044(store,f,models,old,new,a,y,g,fit,held,zh,frozen)
        log("FOLD",f)'''),
        ('    export043(store)', '''    export043(store)
    for key in ("impact","support","contrast"):
        pd.DataFrame(store[key]).to_csv(key+".csv",index=False)''')]
    for before,after in edits:
        assert code.count(before)==1,before
        code = code.replace(before,after)
    compile(code,"train.py","exec")
    path.write_text(code)
    path = out/"kernel-metadata.json"
    meta = json.loads(path.read_bytes())
    meta.update(id="thomastedison/phisinglenai-hostname-044",title="PhisingLenAI Hostname 044")
    meta["dataset_sources"].append("thomastedison/phisinglenai-suffix-044")
    path.write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
