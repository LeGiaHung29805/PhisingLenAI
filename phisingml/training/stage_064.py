"""Stage 063 replay with held-only attribution and frozen cohort definitions."""
import csv
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_063 import build as previous
from .stage_060 import pinned


def build(out):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        previous(base)
        source = (base/"diagnosis.py").read_text()
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    path = Path("reports/kaggle-051/audit.csv")
    pinned(path)
    names = [r["feature"] for r in csv.DictReader(path.read_text().splitlines())]
    assert len(names)==62 and names[61]=="brand_claim_conflict_score"
    code = Path(__file__).with_name("miss_audit_064.py").read_text()
    replacements = {
        "def run():":f"NAMES = {names!r}\n"+code+"\n\ndef run():",
        'spec="e0a1492"':'spec="6dde2fb"',
        "    return z\n": "    return z,cb,b3,raw\n",
        "    y,g,full,text,a,abc = inputs()": """    y,g,full,text,a,abc = inputs()
    gaps = np.full((5,len(y),2),np.nan)
    attrib = np.zeros((len(y),62))
    components = np.zeros((len(y),2))""",
        "base = fit_pair(":"base,cb,platt,raw = fit_pair(",
        "            seen[held] += 1":"""            seen[held] += 1
            h = held[full[held]]
            phi = cb.get_feature_importance(catboost.Pool(abc[h]),type="ShapValues",thread_count=2)
            err = np.max(np.abs(phi.sum(axis=1)-cb.predict(abc[h],prediction_type="RawFormulaVal")))
            assert err<1e-6 and platt.coef_[0,0]>0
            history[-1].update(shap_error=err,platt_slope=platt.coef_[0,0])
            attrib[h] += phi[:,:-1]/5
            components[h] += raw(h)/5
            gaps[s,h] = np.array([cuts["B1"],cuts["B3"]])-base[len(tune):][full[held]]""",
        "    audit(y,g,full,cell,abc,dom,pred)":"""    audit(y,g,full,cell,abc,dom,pred)
    investigate(y,g,full,cell,abc,dom,pred,gaps,attrib,components)""",
    }
    for old,new in replacements.items():
        assert source.count(old)==1,old
        source = source.replace(old,new)
    compile(source,"misses.py","exec")
    meta.update(id="thomastedison/phisinglenai-miss-audit-064",
                title="PhisingLenAI Miss Audit 064",code_file="misses.py")
    out.mkdir(exist_ok=False)
    (out/"misses.py").write_text(source)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
