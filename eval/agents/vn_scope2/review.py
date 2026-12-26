"""Post-run label sensitivity analysis. Never replaces the sealed results."""
import json
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
m = runpy.run_path(str(HERE / "compare.py"))
load = m["load"]


def corrected(labels):
    changes = load(HERE / "errata.json")
    count = 0
    for row in labels:
        if row["family"] in changes:
            old,new,_ = changes[row["family"]]
            for turn in row["expected"]:
                if old in turn["facts"]:
                    turn["facts"][turn["facts"].index(old)] = new
                    count += 1
    return count


def run():
    m["verify"]("freeze.json")
    rows = load(HERE / "input.json")
    predictions = {name:m["runner"]["predict"](rows,name) for name in ("VN1","VN2")}
    m["verify"]("data.lock.json")
    gold = load(HERE / "oracle.json")
    report = {"changed_turns": corrected(gold)}
    groups,_ = m["validate"](rows,gold)
    for name, pred in predictions.items():
        counts,hits,_ = m["BASE"]["score"](groups,pred)
        report[name] = {k:v for k,v in counts.items() if "/" not in k and k not in {"wrong_actor","missed_personal"}}
        report[name]["failed"] = [k for k,v in hits.items() if not v]
    return report


if __name__ == "__main__":
    result = run()
    if sys.argv[1:] == ["--write"]:
        (HERE / "sensitivity.json").write_text(json.dumps(result, indent=2)+"\n",encoding="utf-8")
    else:
        m["check"](load(HERE / "sensitivity.json")==result,"review drift")
    print(result)
