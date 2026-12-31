"""Post-run descriptive breakdown. This is separate from the locked endpoint."""
from collections import Counter,defaultdict
import json
from pathlib import Path
import runpy
import sys


HERE=Path(__file__).resolve().parent
m=runpy.run_path(str(HERE/"compare.py"))
priority=m["priority"]
load=m["load"]


def audit():
    rows=[json.loads(line) for line in m["read"](HERE/"replay.jsonl").splitlines()]
    groups=defaultdict(list)
    for row in rows:
        groups[row["pair"],row["side"]].append(row)
    gold=load(HERE/"oracle.json")
    meta={row["family"]:row for row in gold}
    index={(r["topic"],r["code"]) for r in load(HERE.parent/"vn_scope3/sources.json")["records"]
           if r["scope"]=="ACTION_CANDIDATE"}
    report={}
    for name in ("VN3","VN4"):
        labels=defaultdict(lambda:[0,0])
        issues=Counter()
        attribution=[]
        obligations=Counter()
        fail=defaultdict(list)
        examples=[]
        def add(k,passed):
            labels[k][0]+=int(passed)
            labels[k][1]+=1
        for (pair,side),history in groups.items():
            topic=meta[pair]["group"]
            focus=topic in priority
            for r in history:
                gold=r["gold"]
                p=r[name]
                rid=f'{pair}{side}.{r["turn"]}'
                if gold["mode"] in {"OTHER","CLARIFY"} and (p["facts"] or p["mode"] in {"ANSWER","RETRACT"}):
                    attribution.append(rid)
                for code in p["facts"]:
                    if (p["topic"],code) in index:
                        add("candidate_right",p["topic"]==topic and code in gold["facts"])
                        add("candidate_action_pass",not p["advice_errors"])
                if not focus:
                    continue
                if gold["mode"] in {"ANSWER","RETRACT"}:
                    passed=not p["advice_errors"] and not p["obligation_errors"]
                    add("priority_"+gold["mode"],passed)
                    add(topic+"_"+gold["mode"],passed)
                    if not passed:
                        if p["mode"] in {"CLARIFY","OTHER","BLOCK"}:
                            issues["abstain"]+=1
                        elif p["mode"]!=gold["mode"]:
                            issues["wrong_mode"]+=1
                        elif set(p["facts"])-set(gold["facts"]):
                            issues["extra_or_replaced"]+=1
                        elif set(gold["facts"])-set(p["facts"]):
                            issues["missing"]+=1
                        else:
                            issues["text_only"]+=1
                    obligations.update(p["obligation_errors"])
                    for code in gold["facts"]:
                        # A partial per-code check never substitutes for the full reply.
                        satisfied=not any(err.startswith("missing:"+code+":") for err in p["obligation_errors"])
                        add("required/"+code,satisfied)
                        if not satisfied:
                            fail[code].append(rid)
            if side!="A":
                continue
            final=history[-1][name],groups[pair,"B"][-1][name]
            ok=all(not r["errors"] for r in final)
            add("author_"+pair[0],ok)
            if focus:
                add("focus_"+meta[pair]["kind"],ok)
                add("focus_"+meta[pair]["style"],ok)
                add("focus_opening_topic",history[0][name]["topic"]==topic)
                add("focus_opening",not history[0][name]["errors"])
                if not ok:
                    examples.append(pair)
        report[name]=dict(metrics=dict(sorted(labels.items())),wrong_attribution=attribution,
                          primary_action_failures=dict(issues),specific_errors=dict(sorted(obligations.items())),
                          failed_priority_pairs=sorted(examples),missing_obligations=dict(sorted(fail.items())))
    return report


if __name__=="__main__":
    out=audit()
    target=HERE/"breakdown.json"
    if sys.argv[1:]==["--write"]:
        target.write_text(json.dumps(out,indent=2)+"\n",encoding="utf8",newline="\n")
    else:
        m["check"](out==load(target),"breakdown drift")
    print("Two versions audited.")
