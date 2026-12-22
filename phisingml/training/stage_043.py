"""Keep 032 FULL unchanged and add held-fold error diagnostics."""
import json
from pathlib import Path
import sys

from phisingml.training import stage_032


def build(out):
    stage_032.build(out)
    path = out/"train.py"
    code = path.read_text()
    names = json.loads(Path("src/phisinglenai/features/schema.json").read_bytes())[:28]
    audit = Path("phisingml/training/audit_043.py").read_text()
    edits = [
        ('run="032"', 'run="043"'),
        ('FACTORS = {"FULL":3, "UNIFORM":1}', 'FACTORS = {"FULL":3}'),
        ('def study(',audit+f'\nNAMES043 = {names!r}\n\ndef study('),
        ('store = dict(control={},weights={},rows=[])',
         'store = dict(control={},weights={},rows=[],frames=[],attribution=[])'),
        ('        zh = scores(held)', '''        cuts043 = np.array([choose(y[tune],v,limits["primary"]) for v in ztune.T])
        zh = scores(held)'''),
        ('        log("FOLD",f)', '''        audit043(store,f,held,models,old[held],new[held],a[held],y[held],g[held],zh,cuts043,
                 decisions["primary"][:,held],NAMES043)
        log("FOLD",f)'''),
        ('    pd.DataFrame(store["rows"])','    export043(store)\n    pd.DataFrame(store["rows"])')]
    for before,after in edits:
        assert code.count(before)==1,before
        code = code.replace(before,after)
    compile(code,"train.py","exec")
    path.write_text(code)
    path = out/"kernel-metadata.json"
    meta = json.loads(path.read_bytes())
    meta.update(id="thomastedison/phisinglenai-b1-errors-043",title="PhisingLenAI B1 Errors 043")
    path.write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
