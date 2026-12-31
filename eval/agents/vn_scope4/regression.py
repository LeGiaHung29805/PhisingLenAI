"""Development after opening the labels. Never part of the prospective comparison."""
import json
from pathlib import Path
import runpy
import sys

HERE=Path(__file__).resolve().parent


def replay():
    m=runpy.run_path(str(HERE/"compare.py"))
    m["verify"]("freeze.json")
    m["verify"]("data.lock.json")
    load=m["load"]
    h=m["helpers"]()
    legacy=m["legacy"]
    idx=runpy.run_path(str(m["BASE"]/"rag.py"))["Index"]
    score=runpy.run_path(str(m["BASE"]/"actions.py"))["score"]
    kb=load(m["KB"]/"dialogue-kb.json")
    cls=runpy.run_path(str(HERE/"followup.py"))["Revised"]
    out={}
    for row in load(HERE/"input.json"):
        bot=cls()
        out[row["id"]]=[bot.step(t) for t in row["turns"]]
    pairs={}
    for row in load(HERE/"oracle.json"):
        pairs.setdefault(row["family"],[]).append(row)
    metrics,hits,errors,_=legacy["evaluate"](pairs,out,h["E"],kb,score,idx(fixture=True),idx())
    m["extended"](pairs,out,metrics,hits,errors)
    old=load(HERE/"results.json")
    baseline=set(old["both_failed"]+old["losses"])
    failures={k for k,ok in hits.items() if not ok}
    return dict(status="SEEN_DATA_REGRESSION_ONLY",metrics=metrics,gains=sorted(baseline-failures),
                losses=sorted(failures-baseline))


if __name__=="__main__":
    result=replay()
    file=HERE/"regression.json"
    if sys.argv[1:]==["--write"]:
        file.write_text(json.dumps(result,indent=2)+"\n",encoding="utf8",newline="\n")
    elif json.loads(file.read_text(encoding="utf8"))!=result:
        raise ValueError("drift in regression")
    print("Post-hoc regression only.",result["metrics"]["both_final"],result["losses"])
