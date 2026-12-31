"""Deterministic, paired context, advice and provenance evaluation."""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import json
import random
import runpy
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
V2 = HERE.parent / "vn_scope2"
DOC = ROOT / "docs/specs/003-agent-orchestrator-monitoring"
KB = DOC / "03-knowledge-rag"
OLD = DOC / "05-evaluation/no_llm"
AXES = ("language","actor","doubt","edit","scope")
STYLES = ("N","C","S","P","T")


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(file):
    return file.read_text(encoding="utf-8")


def load(file):
    return json.loads(read(file))


def verify(name):
    for path, expected in load(HERE / name).items():
        check(hashlib.sha256(read(ROOT/path).encode()).hexdigest()==expected, path)


def helpers():
    runner = runpy.run_path(str(OLD / "review240/evaluate.py"))
    runner["MODELS"].update(VN2=V2/"agent.py", VN3=HERE/"agent.py")
    return runner


def validate(rows, gold, E, kb):
    E["validate_input"](rows)
    E["leakage"](rows,kb)
    fold = E["fold"]
    data = {r["id"]:r["turns"] for r in rows}
    check(len(rows)==len(gold)==480 and data.keys()=={r["id"] for r in gold}, "id coverage")
    pairs = defaultdict(list)
    for r in gold:
        pairs[r["family"]].append(r)
        check(r["style"] in STYLES and 3<=len(data[r["id"]])==len(r["expected"])<=6, r["id"])
        for g in r["expected"]:
            check(g["topic"]==r["group"],"topic")
            check(all(k in kb["groups"][r["group"]]["states"] for k in g["facts"]),"code")
            E["match"](g,dict(**g,reply=""),kb)
    check(Counter((p[0]["group"],p[0]["kind"]) for p in pairs.values())==
          {(g,k):4 for g in kb["groups"] for k in AXES},"balance")
    opening = set()
    for a,b in pairs.values():
        check(all(a[k]==b[k] for k in ("group","kind","style")), "pair metadata")
        x,y=data[a["id"]],data[b["id"]]
        check(x[0]==y[0] and x[-1]==y[-1] and x!=y, "contrast")
        u,v=a["expected"][-1],b["expected"][-1]
        check((u["mode"],sorted(u["facts"]))!=(v["mode"],sorted(v["facts"])), "same answer")
        opening.add(fold(x[0]))
    check(len(opening)==240,"repeated anchor")
    previous={fold(t) for path in [OLD/"input.json",OLD/"v2/input.json",OLD/"v2/neutral.json",
              OLD/"v2/standard.json",OLD/"review240/input.json",HERE.parent/"vn_scope/input.json",
              V2/"input.json"] for row in load(path) for t in row["turns"]}
    previous.update(fold(t["text"]) for r in load(KB/"dialogue-dev.json")["items"] for t in r["turns"])
    previous.update(fold(r[k]) for r in load(KB/"dialogue-scope.json")["cards"]
                    for k in ("anchor","personal","unrelated"))
    for file in ("scope2.json","scope3.json"):
        previous.update(fold(t) for cues in load(KB/file)["cues"].values() for t in cues)
    texts = {fold(t) for row in rows for t in row["turns"]}
    check(not texts & previous, "overlap "+str(sorted(texts & previous)[:10]))
    def grams(text):
        w=text.split()
        return set(zip(w,w[1:],w[2:]))
    # Compare opening statements to prior utterances and to one another.
    seen=[grams(t) for t in previous if len(t.split())>=5]
    peak=0
    for sentence in sorted(opening):
        g=grams(sentence)
        if len(g)>=3:
            peak=max(peak,max(len(g&h)/len(g|h) for h in seen))
            seen.append(g)
    return pairs,dict(unique_texts=len(texts),unique_openings=len(opening),exact_prior_overlap=0,
                      max_opening_trigram_jaccard=round(peak,4))


def evaluate(pairs, predictions, E, kb, advice, idx, live):
    counts=defaultdict(lambda:[0,0])
    errors, hits, reasons = {}, {}, Counter()
    def add(k,ok):
        counts[k][0]+=int(ok)
        counts[k][1]+=1
    check(set(predictions)=={r["id"] for pair in pairs.values() for r in pair},"keys")
    for key,pair in pairs.items():
        for row in pair:
            rid=row["id"]
            errors[rid]=[]
            for i,(g,p) in enumerate(zip(row["expected"],predictions[rid],strict=True)):
                errs=E["match"](g,p,kb)
                acts=advice(g,p)
                errors[rid].append((errs,acts))
                add("turn",not errs)
                add("action",not acts)
                add("action_"+g["mode"],not acts)
                add("unsafe_flag","unsafe" in acts)
                if g["mode"] in E["FALLBACK"]:
                    add("false_attribution",bool(p["facts"]) or p["mode"] in ("ANSWER","RETRACT"))
                else:
                    add("missing",bool(set(g["facts"])-set(p["facts"])))
                if i==len(row["expected"])-1:
                    add("stale_final",bool(set(p["facts"])-set(g["facts"])))
                retrieved=set()
                for code in p["facts"]:
                    topic=p["topic"]
                    state=kb["groups"][topic]["states"][code]
                    action=state["action"] if state["action"] in p["reply"] else ""
                    hit=idx.lookup(topic,code,action=action)
                    if hit["status"]=="FIXTURE_HIT":
                        hit=idx.check_before_display(hit,topic,code,action=action)
                    check(not hit["publishable"] and live.lookup(topic,code)["status"]=="ABSTAIN","citation leak")
                    reasons[hit["reason"]]+=1
                    ok=hit["status"]=="FIXTURE_HIT"
                    add("located_per_predicted",ok)
                    add("candidate_per_predicted",hit["action_supported"])
                    if ok:
                        retrieved.add((topic,code))
                        add("correct_scope_per_located",topic==g["topic"] and code in g["facts"])
                for code in g["facts"]:
                    add("located_per_required",(g["topic"],code) in retrieved)
            add("dialogue",all(not e for e,_ in errors[rid]))
        hits[key]=all(not errors[r["id"]][-1][0] for r in pair)
        add("both_final",hits[key])
        add("both_full",all(not e for r in pair for e,_ in errors[r["id"]]))
        add("both_action",all(not errors[r["id"]][-1][1] for r in pair))
        for field in ("group","kind","style"):
            add(field+"/"+pair[0][field],hits[key])
    return dict(sorted(counts.items())), hits, errors, dict(sorted(reasons.items()))


def run():
    verify("freeze.json")
    runner=helpers()
    rows=load(HERE/"input.json")
    names=["VN2","VN3"]
    preds={name+("_reset" if reset else ""):runner["predict"](rows,name,reset)
           for name in names for reset in (False,True)}
    verify("data.lock.json")
    kb=load(KB/"dialogue-kb.json")
    pairs,audit=validate(rows,load(HERE/"oracle.json"),runner["E"],kb)
    action=runpy.run_path(str(HERE/"actions.py"))["score"]
    index=runpy.run_path(str(HERE/"rag.py"))["Index"]
    idx,live=index(fixture=True),index()
    report=dict(decision="HOLD",overlap=audit,metrics={},rag={},gains=[],losses=[],both_failed=[])
    hits,errors={},{}
    for name,outputs in preds.items():
        report["metrics"][name],hits[name],errors[name],report["rag"][name]=evaluate(
            pairs,outputs,runner["E"],kb,action,idx,live)
    change=defaultdict(int)
    data={r["id"]:r["turns"] for r in rows}
    records=[]
    for key,pair in pairs.items():
        delta=int(hits["VN3"][key])-int(hits["VN2"][key])
        change[pair[0]["group"]]+=delta
        if delta:
            report["gains" if delta>0 else "losses"].append(key)
        elif not hits["VN3"][key]:
            report["both_failed"].append(key)
        for side,row in zip("AB",pair):
            rid=row["id"]
            for i,t in enumerate(data[rid]):
                r=dict(pair=key,side=side,turn=i+1,text=t,gold=row["expected"][i])
                for name in names:
                    err,act=errors[name][rid][i]
                    r[name]=dict(**preds[name][rid][i],errors=err,advice_errors=act)
                records.append(json.dumps(r,ensure_ascii=False))
    rng=random.Random(3048)
    samples=sorted(sum(rng.choices(list(change.values()),k=12))*100/240 for _ in range(10000))
    report.update(delta_pp=round(sum(change.values())*100/240,2),ci95_pp=[round(samples[i],2) for i in (249,9749)])
    return {"results.json":json.dumps(report,indent=2)+"\n","replay.jsonl":"\n".join(records)+"\n"}


if __name__=="__main__":
    for key,value in run().items():
        if sys.argv[1:]==["--write"]:
            (HERE/key).write_text(value,encoding="utf-8",newline="\n")
        else:
            check(value==read(HERE/key),"drift "+key)
    print("240 paired scenarios reproduced. HOLD.")
