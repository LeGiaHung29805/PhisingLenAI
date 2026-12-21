"""Stage the 028 design with protocol controls and feature diagnostics."""
import hashlib
import json
from pathlib import Path
import sys
from phisingml.training.stage_028 import build as baseline


def build(out):
    baseline(out)
    path = out/"train.py"
    code = path.read_text()
    root = Path("reports/kaggle-028")
    hashes = json.loads((root/"sha256.json").read_bytes())
    reference = {}
    for name in ("splits","metrics","changes"):
        data = (root/(name+".csv")).read_bytes().replace(b"\r\n",b"\n")
        assert hashlib.sha256(data).hexdigest()==hashes["files"][name+".csv"]
        reference[name] = data.decode()
    protocol = json.loads(Path("reports/protocol-030.json").read_bytes())
    audit = Path("phisingml/training/audit_030.py").read_text()
    changes = [
        ("def evaluate(old,new,a,y,g,template):",audit+"\nREFERENCE = "+repr(reference)+
         "\nPROTOCOL = "+repr(protocol)+"\n\ndef evaluate(old,new,a,y,g,template,variant,store,raw,alt):"),
        ('        log("FOLD",f)','        audit_fold(store,variant,f,held,models,frozen,zh,y[held],raw,alt,old,new)\n        log("FOLD",f)'),
        ('to_csv(name+".csv"','to_csv(variant+"_"+name+".csv"'),
        ('fig.savefig("stability.png",dpi=140)','fig.savefig(variant+"_stability.png",dpi=140)\n    plt.close(fig)'),
        ('run="028"','run="030"'),
        ('config["ci"] = evaluate(lex[tr],hp,num[tr],y[tr],groups[tr],template)',
         'study(lex[tr],hp,num[tr],y[tr],groups[tr],template,config)')]
    for old,new in changes:
        assert code.count(old)==1,old
        code = code.replace(old,new)
    compile(code,"train.py","exec")
    path.write_text(code)
    file = out/"kernel-metadata.json"
    meta = json.loads(file.read_bytes())
    meta.update(id="thomastedison/phisinglenai-b1-features-030",title="PhisingLenAI B1 Features 030")
    meta["dataset_sources"].append("thomastedison/phisinglenai-protocol-030")
    file.write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
