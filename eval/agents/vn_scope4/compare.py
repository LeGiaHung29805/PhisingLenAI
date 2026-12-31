"""Paired, offline VN-SCOPE-4 experiment. Gold never enters a child process."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import random
import runpy
import sys

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"vn_scope3"
legacy=runpy.run_path(str(BASE/"compare.py"))
ROOT,KB=legacy["ROOT"],legacy["KB"]
read,check,load=(legacy[k] for k in ("read","check","load"))
obligations=runpy.run_path(str(HERE/"obligations.py"))
priority=obligations["TOPICS"]
NAMES=("VN3","VN4")


def verify(name):
    for file,sha in load(HERE/name).items():
        check(hashlib.sha256(read(ROOT/file).encode()).hexdigest()==sha,file)


def helpers():
    h=legacy["helpers"]()
    h["MODELS"]["VN4"]=HERE/"agent.py"
    return h


def validate(rows,gold,E,kb):
    pairs,audit=legacy["validate"](rows,gold,E,kb)
    fold=E["fold"]
    strings={fold(t) for r in rows for t in r["turns"]}
    prior={fold(t) for r in load(BASE/"input.json") for t in r["turns"]}
    check(not strings&prior,("prior overlap",sorted(strings&prior)))
    data={r["id"]:r["turns"] for r in rows}
    by_style=Counter()
    by_author=Counter()
    for a,b in pairs.values():
        x,y=data[a["id"]],data[b["id"]]
        check(len(x)==len(y) and x[:-2]==y[:-2] and x[-1]==y[-1] and fold(x[-2])!=fold(y[-2]),"paired intervention")
        check(a["expected"][:-2]==b["expected"][:-2],"shared history")
        by_style[a["group"],a["style"]]+=1
        by_author[a["group"],a["family"][0]]+=1
    check(len(by_style)==60 and set(by_style.values())=={4},"unbalanced style")
    check(len(by_author)==36 and set(by_author.values())=={6,7},"author coverage")
    def grams(s):
        w=s.split()
        return set(zip(w,w[1:],w[2:]))
    prev=[grams(t) for t in prior if len(t.split())>=5]
    openings=[grams(fold(data[a["id"]][0])) for a,b in pairs.values()]
    peak=max(len(x&y)/len(x|y) for x in openings for y in prev)
    audit["max_opening_vs_vn3_trigram"]=round(peak,4)
    audit["authors_per_topic"]=3
    return pairs,audit


def extended(pairs,preds,metrics,hits,errors):
    def add(k,passed):
        v=metrics.setdefault(k,[0,0])
        v[0]+=int(passed)
        v[1]+=1
    details={}
    for key,pair in pairs.items():
        topic=pair[0]["group"]
        rows=[preds[r["id"]] for r in pair]
        same=rows[0][-1]["reply"]==rows[1][-1]["reply"]
        add("identical_final",same)
        add("opening",not errors[pair[0]["id"]][0][0])
        if topic in priority:
            add("priority_pair",hits[key])
            add("priority_identical",same)
        for r in pair:
            rid=r["id"]
            for i,(g,p) in enumerate(zip(r["expected"],preds[rid],strict=True)):
                err,adv=errors[rid][i]
                details[rid,i]=[]
                if i==len(preds[rid])-1:
                    add("one_final",not err)
                if g["mode"]=="ANSWER":
                    add("overask",p["mode"]=="CLARIFY")
                if topic not in priority:
                    continue
                add("priority_turn",not err)
                if g["mode"] in ("OTHER","CLARIFY"):
                    add("priority_false",p["mode"] in ("ANSWER","RETRACT") or bool(p["facts"]))
                    continue
                issues=obligations["score"](g,p["reply"])
                details[rid,i]=issues
                passed=not issues and not adv
                add("obligations",not issues)
                add("joint_action",passed)
                add("joint_action/"+topic,passed)
                add("joint_context_action",passed and not err)
                add("critical",any(x.startswith("critical:") for x in issues))
                if len(g["facts"])>1:
                    add("joint_two_slots",passed)
    return details


def run():
    verify("freeze.json")
    h=helpers()
    rows=load(HERE/"input.json")
    preds={name+("_reset" if reset else ""):h["predict"](rows,name,reset)
           for name in NAMES for reset in (False,True)}
    verify("data.lock.json")
    kb=load(KB/"dialogue-kb.json")
    pairs,audit=validate(rows,load(HERE/"oracle.json"),h["E"],kb)
    advice=runpy.run_path(str(BASE/"actions.py"))["score"]
    index=runpy.run_path(str(BASE/"rag.py"))["Index"]
    idx,live=index(fixture=True),index()
    result=dict(decision="HOLD",overlap=audit,metrics={},rag={},gains=[],losses=[],both_failed=[])
    errors,hits,details={},{},{}
    for name,pred in preds.items():
        metrics,hits[name],errors[name],result["rag"][name]=legacy["evaluate"](
            pairs,pred,h["E"],kb,advice,idx,live)
        details[name]=extended(pairs,pred,metrics,hits[name],errors[name])
        result["metrics"][name]=dict(sorted(metrics.items()))
    data={r["id"]:r["turns"] for r in rows}
    records=[]
    changes=defaultdict(int)
    for key,pair in pairs.items():
        diff=int(hits["VN4"][key])-int(hits["VN3"][key])
        changes[pair[0]["group"]]+=diff
        if diff or not hits["VN4"][key]:
            result[{1:"gains",-1:"losses",0:"both_failed"}[diff]].append(key)
        for side,row in zip("AB",pair):
            rid=row["id"]
            for i,t in enumerate(data[rid]):
                line=dict(pair=key,side=side,turn=i+1,text=t,gold=row["expected"][i])
                for name in NAMES:
                    errs,adv=errors[name][rid][i]
                    line[name]=dict(**preds[name][rid][i],errors=errs,advice_errors=adv,
                                    obligation_errors=details[name][rid,i])
                records.append(json.dumps(line,ensure_ascii=False))
    rng=random.Random(4048)
    samples=sorted(sum(rng.choices(list(changes.values()),k=12))*100/240 for _ in range(10000))
    result.update(delta_pp=round(sum(changes.values())*100/240,2),ci95_pp=[round(samples[i],2) for i in (249,9749)])
    return {"results.json":json.dumps(result,indent=2)+"\n","replay.jsonl":"\n".join(records)+"\n"}


if __name__=="__main__":
    for name,value in run().items():
        if sys.argv[1:]==["--write"]:
            (HERE/name).write_text(value,encoding="utf8",newline="\n")
        else:
            check(value==read(HERE/name),"drift "+name)
    print("VN3 vs VN4, 240 pairs. HOLD.")
