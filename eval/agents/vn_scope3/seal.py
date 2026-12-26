"""Compile isolated author sheets. The compiler never invokes inference."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import runpy
import re

HERE = Path(__file__).resolve().parent
bench = runpy.run_path(str(HERE / "compare.py"))
check = bench["check"]

# Explicit binding prevents dependence on JSON field iteration order.
SLOTS = {
    "BANK":"PENDING DEBITED NOT_RECEIVED RECEIVED",
    "SHOP":"PART_REFUND FULL_REFUND OUTSIDE IN_APP",
    "EDU":"PROXY SELF DOC_SENT DOC_LOCAL",
    "RECOVERY":"FEE_UNPAID FEE_SENT ACCESS_DENIED ACCESS_GIVEN",
    "DELIVERY":"MULTIPLE ONE MISMATCH MATCH",
    "SOCIAL":"SCANNED APPROVED DENIED AGREED",
    "TRAVEL":"FOUND ABSENT SWITCHED UNCHANGED",
    "LOAN":"NOTICE DISBURSED OWN RELATIVE",
    "PUBLIC":"REQUESTED GRANTED DOWNLOADED INSTALLED",
    "JOB":"UNPAID PART_PAID CHANGED SAME",
    "INVEST":"DISPLAY CREDITED FEE_EXTRA FEE_DEDUCT",
    "REWARD":"ENTERED NO_ENTRY BUY_MORE PAY_FEE",
}


def parse(group, raw):
    phrase, code = [s.strip() for s in raw.rsplit("=",1)]
    mode = "RETRACT" if code.startswith("-") else "ANSWER"
    check(bool(phrase) and len(phrase)<=500 and "=" not in phrase, raw)
    if code.upper() in {"CLARIFY","OTHER"}:
        mode, facts = code.upper(),[]
    else:
        letters = code.lower().lstrip("-").replace(" ","").split("+")
        check(all(x in set("abcd") for x in letters), raw)
        slots = dict(zip("abcd",SLOTS[group].split()))
        facts = [slots[x] for x in letters]
        check(len(letters)==len(set("01"["abcd".index(x)//2] for x in letters)),raw)
        check(not {"GRANTED","DOWNLOADED"}<=set(facts),raw)
    return phrase, dict(topic=group,mode=mode,facts=facts)


def build(source):
    rng = random.Random(34087)
    labels,items,proof=[],[],{}
    for name in ("a","b","c"):
        raw = (source/(name+".txt")).read_text(encoding="utf-8-sig")
        proof[name]=hashlib.sha256(raw.encode()).hexdigest()
        lines=[t.strip() for t in raw.splitlines() if t.strip()]
        check(len(lines)==80,(name,len(lines)))
        for i,line in enumerate(lines,1):
            loc = name+str(i).zfill(2)
            group,kind,style,*shared,left,right,final=[s.strip() for s in line.split("|")]
            check(1<=len(shared)<=4 and "=" not in final and len(final)>5,loc)
            common=[parse(group,s) for s in shared]
            check(common[0][1]["mode"]=="ANSWER",loc)
            for choice in (left,right):
                steps=common+[parse(group,choice)]
                current=None
                for _,label in steps:
                    if label["mode"]=="OTHER":
                        continue
                    if label["mode"]=="RETRACT":
                        check(current and set(label["facts"])<set(current["facts"]) and
                              len(label["facts"])+1==len(current["facts"]), (loc,line))
                    current=label
                final_label=dict(current)
                if final_label["mode"]=="RETRACT":
                    final_label["mode"]="ANSWER"
                rid="V%08X"%rng.getrandbits(32)
                labels.append(dict(id=rid,family=loc.upper(),group=group,style=style,kind=kind,
                                   expected=[l for _,l in steps]+[final_label]))
                items.append(dict(id=rid,turns=[t for t,_ in steps]+[final]))
    rng.shuffle(items)
    return items,labels,proof


def main():
    args=argparse.ArgumentParser()
    args.add_argument("directory",type=Path)
    args.add_argument("--write",action="store_true")
    opt=args.parse_args()
    bench["verify"]("freeze.json")
    rows,gold,proof=build(opt.directory)
    kb=bench["load"](bench["KB"]/"dialogue-kb.json")
    pairs,audit=bench["validate"](rows,gold,bench["helpers"]()["E"],kb)
    print(len(pairs),sum(len(r["turns"]) for r in rows),audit)
    if opt.write:
        lock={}
        for file,value in (("input.json",rows),("oracle.json",gold),("author-hashes.json",proof)):
            text="[\n  "+",\n  ".join(json.dumps(r,ensure_ascii=False,separators=(",",":")) for r in value)+"\n]\n" if isinstance(value,list) else json.dumps(value,indent=2)+"\n"
            path=HERE/file
            path.write_text(text,encoding="utf-8",newline="\n")
            lock[path.relative_to(bench["ROOT"]).as_posix()]=hashlib.sha256(text.encode()).hexdigest()
        lock[(HERE/"seal.py").relative_to(bench["ROOT"]).as_posix()]=hashlib.sha256(
            bench["read"](HERE/"seal.py").encode()).hexdigest()
        (HERE/"data.lock.json").write_text(json.dumps(lock,indent=2)+"\n",encoding="utf-8",newline="\n")


if __name__=="__main__":
    main()
