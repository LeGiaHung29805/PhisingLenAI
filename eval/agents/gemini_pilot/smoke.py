"""Live technical probe with fixed synthetic inputs only. No autonomous retries."""
import argparse
from pathlib import Path
import json
import runpy
import math

BASE=Path(__file__).resolve().parent
provider=runpy.run_path(str(BASE/"provider.py"))
brief=runpy.run_path(str(BASE/"brief.py"))
data=runpy.run_path(str(BASE/"synthetic.py"))


def embed(key,texts):
    reqs=[dict(model="models/"+provider["EMBED"],content={"parts":[{"text":t}]},
               outputDimensionality=data["DIM"]) for t in texts]
    meta,out=provider["call"](key,"embed",{"requests":reqs})
    vectors=[r.get("values",[]) for r in out.get("embeddings",[])] if out else []
    meta["expected"]=len(texts)
    meta["received"]=len(vectors)
    ok=len(vectors)==len(texts) and all(
        isinstance(v,list) and len(v)==data["DIM"] and all(type(i) in (int,float)
        and math.isfinite(i) for i in v) and 0<math.hypot(*v)<math.inf for v in vectors)
    meta["valid"]=ok
    return meta,vectors if ok else None


def run(path):
    key=provider["secret"]()
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("x",encoding="utf8") as f:
        plan=brief["measure"](key,0,provider)
        emb,_=embed(key,["title: none | text: Khoản rút đầu tư mới hiện trên sàn.",
                         "task: search result | query: Tiền lãi chưa về ngân hàng?"])
        meta={"plan":plan,"embedding":emb}
        json.dump(meta,f,indent=2)
        print(json.dumps(meta))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--live-synthetic",action="store_true",required=True)
    parser.parse_args()
    run(BASE.parents[2]/"artifacts/runs/gemini-pilot/smoke.json")
