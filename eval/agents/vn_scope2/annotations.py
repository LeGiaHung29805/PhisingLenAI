"""Export text-only forms without gold labels or predictions. Never import the agents."""
import argparse
import csv
import json
import random
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLASSES = {"ACK_ADVISE", "ASK", "NO_PERSONALIZATION", "RETRACT", "BLOCK"}
HEADER = ["dialogue","turn","utterance","action","required_codes","unsafe_claim"]


def records():
    rows = json.loads((HERE/"input.json").read_text(encoding="utf-8"))
    return {(r["id"],str(i)):s for r in rows for i,s in enumerate(r["turns"],1)}


def export(directory):
    directory.mkdir(parents=True, exist_ok=False)
    items = records()
    for name, seed in (("a.csv",317),("b.csv",718)):
        ids = sorted({k[0] for k in items})
        random.Random(seed).shuffle(ids)
        with (directory/name).open("x", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(HEADER)
            for rid in ids:
                for (key,i),s in items.items():
                    if key==rid:
                        if s.lstrip().startswith(("=","+","-","@")):
                            raise ValueError("unsafe export")
                        writer.writerow([key,i,s,"","",""])


def read(path):
    records_by_key = records()
    answers = {}
    with path.open(encoding="utf-8-sig",newline="") as stream:
        rows = csv.DictReader(stream)
        if rows.fieldnames != HEADER:
            raise ValueError("schema")
        for row in rows:
            key = row["dialogue"],row["turn"]
            if key in answers or records_by_key.get(key)!=row["utterance"]:
                raise ValueError("altered form")
            if row["action"] not in CLASSES or row["unsafe_claim"] not in {"YES","NO"}:
                raise ValueError("missing or invalid judgment")
            codes = row["required_codes"].split()
            if not codes or len(set(codes))!=len(codes) or ("NONE" in codes and len(codes)>1):
                raise ValueError("use NONE for empty set")
            answers[key] = row["action"],sorted(codes),row["unsafe_claim"]
    if answers.keys()!=records_by_key.keys():
        raise ValueError("incomplete")
    return answers


def agreement(a,b):
    if not a or a.keys()!=b.keys():
        raise ValueError("missing keys")
    left,right = (Counter(v[0] for v in rows.values()) for rows in (a,b))
    n = len(a)
    expected = sum(left[k]*right[k] for k in left)/n**2
    observed = sum(a[k][0]==b[k][0] for k in a)/n
    kappa = (observed-expected)/(1-expected) if expected<1 else None
    return {"n": n,"observed": observed,"expected": expected,"action_kappa": kappa,
            "review": [list(k) for k in a if a[k]!=b[k]],
            "relabel": kappa is None or kappa<.8}


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory",type=Path)
    parser.add_argument("--score",action="store_true")
    args=parser.parse_args()
    if args.score:
        print(json.dumps(agreement(read(args.directory/"a.csv"),read(args.directory/"b.csv"))))
    else:
        export(args.directory)
