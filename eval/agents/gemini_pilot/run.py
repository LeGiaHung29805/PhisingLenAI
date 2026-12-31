"""One opt-in run over five new synthetic plans and a separate retrieval batch."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
import math
from pathlib import Path
import runpy
import time

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[2]/"artifacts/runs/gemini-pilot"
smoke=runpy.run_path(str(HERE/"smoke.py"))
provider=smoke["provider"]
brief=smoke["brief"]
ranking=runpy.run_path(str(HERE/"ranking.py"))
data=smoke["data"]


def hashes():
    return {k:hashlib.sha256((HERE/k).read_text(encoding="utf8").encode()).hexdigest()
            for k in ("brief.py","synthetic.py","provider.py","smoke.py","ranking.py","run.py")}


def check():
    if json.loads((HERE/"lock.json").read_text(encoding="utf8"))!=hashes():
        raise SystemExit("Experiment changed. Review before re-pinning.")


def run():
    check()
    key=provider["secret"]()
    OUT.mkdir(exist_ok=True,parents=True)
    with (OUT/"observations.jsonl").open("x",encoding="utf8",newline="\n") as f:
        def record(line):
            f.write(json.dumps(line,separators=(",",":"))+"\n")
            f.flush()
        meta,vectors=smoke["embed"](key,data["texts"]())
        record(dict(embedding=meta,retrieval=ranking["evaluate"](vectors) if vectors else None))
        print("Embedding",meta["status"],meta["received"],flush=True)
        # Each row is a separate fictitious owner. One generation attempt at most per row.
        for i in range(1,len(brief["CASES"])):
            obs=brief["measure"](key,i,provider)
            record(dict(sample=obs))
            status=(obs["plan"] or obs["count"])["status"]
            print(i+1,status,obs["validation"],obs["served"],flush=True)
            if status in (400,401,403,404,429) or obs["plan"] is None:
                break
            if i+1<len(brief["CASES"]):
                time.sleep(6.1)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--live-synthetic",action="store_true",required=True)
    parser.parse_args()
    run()
