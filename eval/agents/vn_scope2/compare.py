"""Paired chronological replay. No access to gold labels in inference subprocesses."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import random
import runpy
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = HERE.parent / "vn_scope"
BASE = runpy.run_path(str(OLD / "compare.py"))
runner, E, check, kb = (BASE[k] for k in ("runner", "E", "check", "kb"))
runner["MODELS"].update({"VN1": OLD / "scope.py", "VN2": HERE / "agent.py"})
load, read = BASE["load"], BASE["read"]


def verify(name):
    for filename, digest in load(HERE / name).items():
        check(hashlib.sha256(read(ROOT / filename).encode()).hexdigest() == digest, filename)


def validate(rows, gold):
    E["validate_input"](rows)
    E["leakage"](rows, kb)
    data = {r["id"]:r["turns"] for r in rows}
    check(len(rows) == len(gold) == 192 and set(data) == {r["id"] for r in gold}, "keys")
    pairs = defaultdict(list)
    for r in gold:
        pairs[r["family"]].append(r)
        check(4 <= len(data[r["id"]]) == len(r["expected"]) <= 7, "length")
        check(all(g["topic"] == r["group"] for g in r["expected"]), "topic label")
    axes = "expression actor mixed objects time repair withdraw uncertain".split()
    check(Counter((p[0]["group"],p[0]["kind"]) for p in pairs.values()) ==
          {(g,k):1 for g in kb["groups"] for k in axes}, "coverage")
    for a,b in pairs.values():
        check((a["group"],a["kind"],a["register"]) == (b["group"],b["kind"],b["register"]), "metadata")
        x,y = data[a["id"]], data[b["id"]]
        check(x[0]==y[0] and x[-1]==y[-1] and x!=y, "contrast")
        check(a["expected"][-1]!=b["expected"][-1], "indistinguishable labels")
    fold = E["fold"]
    old = BASE["OLD"]
    header = [old / n for n in ("input.json","v2/input.json","v2/neutral.json","v2/standard.json",
                                "review240/input.json")] + [OLD / "input.json"]
    previous = {fold(t) for path in header for r in load(path) for t in r["turns"]}
    previous.update(fold(t["text"]) for x in load(BASE["KB"] / "dialogue-dev.json")["items"] for t in x["turns"])
    previous.update(fold(x[k]) for x in load(BASE["KB"] / "dialogue-scope.json")["cards"]
                    for k in ("anchor","personal","unrelated"))
    previous.update(fold(t) for cues in load(BASE["KB"] / "scope2.json")["cues"].values() for t in cues)
    fresh = {fold(t) for row in rows for t in row["turns"]}
    check(not previous.intersection(fresh), "reused sentence")
    return pairs, len(fresh)


def run():
    verify("freeze.json")
    rows = load(HERE / "input.json")
    trials = {name+("_reset" if reset else ""): runner["predict"](rows, name, reset)
              for name in ("VN1","VN2") for reset in (False,True)}
    verify("data.lock.json")
    pairs, unique = validate(rows, load(HERE / "oracle.json"))
    report = {"decision":"HOLD", "unique_normalized":unique, "metrics":{}, "gains":[], "losses":[], "both_failed":[]}
    details, hits = {}, {}
    for name,pred in trials.items():
        counts, hits[name], errors = BASE["score"](pairs, pred)
        # VN1's actor and mixed diagnostics used offsets specific to the old dataset.
        for k in ("wrong_actor","missed_personal"):
            counts.pop(k,None)
        report["metrics"][name] = counts
        details[name] = errors
    diff = defaultdict(int)
    data = {r["id"]:r["turns"] for r in rows}
    replay = ["# VN-SCOPE-2 · So sánh từng lượt", "", "[Đọc báo cáo](README.md) · Dấu × chỉ lượt sai. Chỉ dùng để kiểm thử.", ""]
    for key,pair in pairs.items():
        delta = int(hits["VN2"][key])-int(hits["VN1"][key])
        diff[pair[0]["group"]] += delta
        if delta:
            report["gains" if delta > 0 else "losses"].append(key)
        elif not hits["VN1"][key]:
            report["both_failed"].append(key)
        replay.extend([f"## {key} · {pair[0]['group']} · {pair[0]['kind']}", "",
                       "| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |","|---|---|---|---|---|"])
        def fmt(t):
            return " ".join([t["topic"] or "∅",t["mode"],*t["facts"]])
        for branch,row in zip("AB",pair):
            rid = row["id"]
            for i, text in enumerate(data[rid]):
                cells = [("× " if details[name][rid][i] else "✓ ")+fmt(trials[name][rid][i]) for name in ("VN1","VN2")]
                replay.append(f"| {branch}{i+1} | {text} | {fmt(row['expected'][i])} | {cells[0]} | {cells[1]} |")
        replay.append("")
    rng = random.Random(624)
    samples = sorted(sum(rng.choices(list(diff.values()),k=12))*100/96 for _ in range(10000))
    report.update(delta_pp=round(sum(diff.values())*100/96,2),ci95_pp=[round(samples[i],2) for i in (249,9749)])
    return {"results.json":json.dumps(report,indent=2)+"\n","replay.md":"\n".join(replay)}


if __name__ == "__main__":
    for name,result in run().items():
        if sys.argv[1:] == ["--write"]:
            (HERE / name).write_text(result, encoding="utf-8",newline="\n")
        else:
            check(read(HERE / name)==result,"result drift")
    print("Reproduced 96 pairs, VN-SCOPE-1 and VN-SCOPE-2. HOLD.")
