"""Stage the 028 design with path ablations."""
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
    audit = Path("phisingml/training/audit_031.py").read_text()
    replay_check = """            t = bundle["thresholds"]["b1"]
            log("RAW_REPLAY",name,method,m["tp"],m["fp"],float(np.min(abs(p-t))))
            if (m["tp"],m["fp"])!=counts:
                # Validation thresholds are observed ROC scores. Resolve only a single numeric tie.
                tie = (p<t)&(t-p<=1e-12)
                assert name=="validation" and tie.sum()==1
                log("REPLAY_TIE",method,float((t-p)[tie][0]))
                m = score(truth,np.where(tie,t,p),t)
            assert (m["tp"],m["fp"])==counts"""
    changes = [
        ('            assert (m["tp"],m["fp"])==counts',replay_check),
        ('w = trial_weights("B",y[fit],a[fit])','w = trial_weights("B",y[fit],raw[fit])'),
        ('        ci[k] = paired_ci(y,g,v)', '        ci[k] = paired_ci(y,g,v)\n        if k=="primary":\n            if variant=="FULL":\n                store["full"] = v.copy()\n            else:\n                for i,method in enumerate(METHODS):\n                    ci["vs_full_"+method] = paired_ci(y,g,np.stack([store["full"][i],v[i]]))'),
        ("def evaluate(old,new,a,y,g,template):",audit+"\nREFERENCE = "+repr(reference)+
         "\n\ndef evaluate(old,new,a,y,g,template,variant,store,raw):"),
        ('        log("FOLD",f)','        audit_fold(store,variant,f,held,raw,y,w,decisions["primary"][:,held])\n        log("FOLD",f)'),
        ('to_csv(name+".csv"','to_csv(variant+"_"+name+".csv"'),
        ('fig.savefig("stability.png",dpi=140)','fig.savefig(variant+"_stability.png",dpi=140)\n    plt.close(fig)'),
        ('run="028"','run="031"'),
        ('config["ci"] = evaluate(lex[tr],hp,num[tr],y[tr],groups[tr],template)',
         'study(lex[tr],hp,num[tr],y[tr],groups[tr],template,config)')]
    for old,new in changes:
        assert code.count(old)==1,old
        code = code.replace(old,new)
    compile(code,"train.py","exec")
    path.write_text(code)
    file = out/"kernel-metadata.json"
    meta = json.loads(file.read_bytes())
    meta.update(id="thomastedison/phisinglenai-b1-path-031",title="PhisingLenAI B1 Path 031")
    file.write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
