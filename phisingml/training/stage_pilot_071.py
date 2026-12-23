"""First verify the 070 anchor on nested fractions of each pilot learn fold."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_071 import build as previous


def build(out):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        ref = json.loads(Path("reports/scale-011.json").read_bytes())
        data = json.loads(Path("reports/kaggle-070/groups070.json").read_bytes())
        data.update(extractor=ref["extractor"],study="pilot fractions only")
        path = Path(tmp)/"pilot.json"
        path.write_text(json.dumps(data))
        previous(base,path)
        code = (base/"html_scale.py").read_text()
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    code = code[:code.index("    data = np.load(verified(\"html071.npz\"")]+"""
    assert len(pool)==77243 and hash70(pool)==POOL_SHA
"""+code[code.index("    tick = time.monotonic()",code.index("def fit71")):]
    code = code[:code.index("    fits,scores = [],{}")]+"""    return raw,{},info


"""+code[code.index("def run():"):]
    code = code[:code.index("            pilot,row = variant")]+"""            cuts = {name:CUTS[seed,k,name] for name in ("B1","B3",*WEIGHTS)}
            order = np.random.default_rng(seed*100+k).permutation(np.unique(merged[learn]))
            for level,pct in (("pilot",100),("25pct",25),("50pct",50)):
                sub = learn[np.isin(merged[learn],order[:len(order)*pct//100])]
                v3,row = variant(abc,y,sub,cal,held,full,base,None)
                history.append(dict(seed=seed,fold=k,level=level,groups=len(np.unique(merged[sub])),
                                    sha256=hash70(sub),b1_iter=model[-1].n_iter_[0],**row))
                q,n = v3[:,1],int(full[sub].sum())
"""+code[code.index("                routes = list(fixed"):]
    assert "html071.npz" not in code
    compile(code,"pilot.py","exec")
    meta.update(id="thomastedison/phisinglenai-pilot-curve-071",title="PhisingLenAI Pilot Curve 071",
                code_file="pilot.py")
    meta["dataset_sources"].remove("thomastedison/phisinglenai-html-071")
    out.mkdir()
    (out/"pilot.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
