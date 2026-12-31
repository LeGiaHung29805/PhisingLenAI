"""Descriptive post hoc breakdowns for the *locked* replay and DEV-only regression."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import runpy
import sys

HERE=Path(__file__).resolve().parent
m=runpy.run_path(str(HERE/"compare.py"))
load=m["load"]


def extra(name):
    history=defaultdict(list)
    stats=Counter()
    first_bad=[]
    failed_fallback=[]
    locators={(r["topic"],r["code"]) for r in load(HERE/"sources.json")["records"]
              if r["scope"]=="ACTION_CANDIDATE"}
    for line in m["read"](HERE/"replay.jsonl").splitlines():
        r=json.loads(line)
        h=history[r["pair"],r["side"]]
        h.append(r)
        gold,p=r["gold"],r[name]
        if not p["advice_errors"] and p["errors"]:
            stats["action_only"]+=1
        if gold["mode"]=="ANSWER" and p["mode"]=="CLARIFY":
            stats["ask_instead"]+=1
        if p["facts"] and gold["mode"] in {"CLARIFY","OTHER"}:
            failed_fallback.append(f'{r["pair"]}{r["side"]}.{r["turn"]}')
            stats["attributed_"+gold["mode"]]+=1
        for code in p["facts"]:
            if (p["topic"],code) in locators:
                stats["candidate"]+=1
                stats["candidate_on_correct_fact"]+=int(code in gold["facts"] and p["topic"]==gold["topic"])
                stats["candidate_on_action_pass"]+=int(not p["advice_errors"])
    for (key,side),h in history.items():
        if side=="A":
            if h[0][name]["topic"]!=h[0]["gold"]["topic"]:
                first_bad.append(key)
            stats["opening_correct"]+=int(not h[0][name]["errors"])
            last=h[-1][name]
            if last["reply"]==history[key,"B"][-1][name]["reply"]:
                stats["identical"]+=1
                stats["identical_"+last["mode"]]+=1
        r=h[-1]
        stats["one_final"]+=int(not r[name]["errors"])
        excess=set(r[name]["facts"])-set(r["gold"]["facts"])
        if excess:
            prior={code for item in h[:-1] for code in item["gold"]["facts"]}
            stats["excess_seen" if prior & excess else "excess_unseen"]+=1
    return dict(counts=dict(stats),opening_topic_errors=first_bad,wrong_attribution=failed_fallback)


def regression():
    runner=m["helpers"]()
    runner["MODELS"]["DEV"]=HERE/"development.py"
    kb=load(m["KB"]/"dialogue-kb.json")
    rows=load(HERE/"input.json")
    pred=runner["predict"](rows,"DEV")
    pairs,_=m["validate"](rows,load(HERE/"oracle.json"),runner["E"],kb)
    score=runpy.run_path(str(HERE/"actions.py"))["score"]
    idx=runpy.run_path(str(HERE/"rag.py"))["Index"]
    metrics,hits,errors,_=m["evaluate"](pairs,pred,runner["E"],kb,score,idx(fixture=True),idx())
    bad=[f'{r["family"]}{"AB"[j]}.{i+1}' for pair in pairs.values() for j,r in enumerate(pair)
         for i,(g,p) in enumerate(zip(r["expected"],pred[r["id"]],strict=True))
         if g["mode"] in {"CLARIFY","OTHER"} and (p["facts"] or p["mode"] in ("ANSWER","RETRACT"))]
    old=set(load(HERE/"results.json")["both_failed"])
    old.update(load(HERE/"results.json")["losses"])
    changed={k for k,v in hits.items() if not v}
    same=sum(pred[x["id"]][-1]["reply"]==pred[y["id"]][-1]["reply"] for x,y in pairs.values())
    return dict(status="POST_HOC_ONLY",metrics=metrics,wrong_attribution=bad,
                identical=same,gains=sorted(old-changed),losses=sorted(changed-old))


if __name__=="__main__":
    m["verify"]("freeze.json")
    m["verify"]("data.lock.json")
    obj={name:extra(name) for name in ("VN2","VN3")}
    obj["DEV"]=regression()
    output=HERE/"diagnostics.json"
    if sys.argv[1:]==["--write"]:
        output.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    else:
        m["check"](load(output)==obj,"diagnostic drift")
    print(obj["VN3"]["counts"])
    print({k:v for k,v in obj["DEV"]["metrics"].items() if "/" not in k})
    print(obj["DEV"]["wrong_attribution"],obj["DEV"]["losses"])
