"""Reconcile the public dictionary, project history and aggregate offline audit.

Run from the repository root with --check. No Kaggle credential or raw data required.
"""
import argparse
import csv
from collections import Counter, defaultdict
from hashlib import sha256
import io
import math
from pathlib import Path
import tempfile

from .history_082 import digest, read, require, validate_files
from .stage_087 import build
from .pairs_087 import build as build_pairs

OUT = Path("reports/kaggle-087")
IDS = set(range(1, 71)) - {7, 8, 9}
SAME = {11:0, 21:8, 28:5, 32:21, 35:17, 38:20, 48:30}
MASKS = ("all", "html", "no_html", "early", "late", "en", "other", "unknown",
         "http_root", "http_path", "https_root", "https_path")


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def history_check():
    runs = sorted([f"{i:03}" for i in range(1,87)]+["075b"])
    history = records(OUT/"history.csv")
    require([row["run"] for row in history] == runs, "incomplete history")
    for row in history:
        for key, sha in [("next_turn","next_sha256"),("lessons","lessons_sha256")]:
            path = Path(row[key])
            require("-"+row["run"]+"-" in path.name and digest(path.read_bytes()) == row[sha], row[key])
        require(Path(row["report"]).exists(), row["report"])
    extra = records(OUT/"tried.csv")
    require(len(extra) == len({(x["family"],x["feature"]) for x in extra}) == 115, "historic features")
    counts = Counter(f for row in records(Path("reports/kaggle-060/history.csv"))
                     if row["trial"] in ("Form","Navigation") for f in row["extras"].split("|"))
    for row in extra:
        require(Path(row["reference"]).is_file() and set(row["runs"].split(",")) <= set(runs), "reference")
        if row["family"] == "059":
            n = counts[row["feature"]]
            require(row["usage"] == (f"fit_060_{n}_of_25" if n else "measured_059_not_fit_060"), "060 fits")
    mapping = records(OUT/"mapping.csv")
    require([int(row["fid"]) for row in mapping] == list(range(1,71)), "dictionary order")
    require(Counter(row["relation"] for row in mapping) ==
            dict(same=7,partial=41,new=18,derived=1,blocked=3), "relations")
    reverse = records(OUT/"b3.csv")
    old = records(Path("reports/kaggle-051/audit.csv"))
    require(len(reverse) == len(old) == 62, "B3 width")
    for i, (row, source) in enumerate(zip(reverse, old, strict=True)):
        require(int(row["index"]) == i and row["field"] == source["feature"], "B3 order")
        for name, kinds in [("same",["same"]),("related",["partial","derived"]),("blocked",["blocked"])]:
            hits = ["F"+x["fid"] for x in mapping if str(i) in x["b3_index"].split(",") and x["relation"] in kinds]
            require(row[name] == "|".join(hits), "reverse mapping")
    for row in mapping:
        k = int(row["fid"])
        require((row["relation"] == "blocked") == (k not in IDS), "resource or label dependent")
        require(set(row["related_runs"].split(",")) <= set(runs), "unknown run")
        require(row["b3_fields"] == "|".join(reverse[int(i)]["field"] for i in row["b3_index"].split(",") if i),
                "unmapped B3 column")
    return mapping



def verify_profiles(profiles):
    require(len(profiles) == len(IDS)*len(MASKS), "coverage size")
    table = {(int(x["fid"]),x["subset"]):x for x in profiles}
    require(set(table) == {(k,name) for k in IDS for name in MASKS}, "coverage coordinates")
    for (k, mask), row in table.items():
        rows, valid, levels, n, ng, groups, top = (int(row[key]) for key in
            ("rows","available","levels","active","active_groups","groups","top_group"))
        require(0 <= ng <= groups <= rows and ng <= n <= valid <= rows and 0 <= levels <= valid, "bounds")
        require((0 < top <= n and top*ng >= n) if n else top == ng == 0, "group maximum")
        require(row["rate"] and math.isclose(float(row["rate"]),n/valid) if valid else not row["rate"], "rate")
        require(row["dominant"] and math.isclose(float(row["dominant"]),top/n) if n else not row["dominant"], "concentration")
        if k <= 47 or mask == "html":
            require(valid == rows, "unexpected missing")
        if k > 47 and mask == "no_html":
            require(valid == 0, "HTML imputed")
    for k in sorted(IDS):
        row = table[k,"all"]
        require((int(row["rows"]),int(row["groups"]),int(row["available"])) ==
                (10889,8321,10889 if k <= 47 else 10787), "train bounds")
        require(int(table[k,"html"]["rows"]) == 10787, "markup")
        for masks in (MASKS[1:3], MASKS[3:5], MASKS[5:8], MASKS[8:]):
            for col in ("rows","available","active"):
                require(sum(int(table[k,name][col]) for name in masks) == int(row[col]), "subsets")
    return table


def summary():
    mapping = history_check()
    table = verify_profiles(records(OUT/"coverage.csv"))
    equal = defaultdict(list)
    for row in records(OUT/"equality.csv"):
        k, t = int(row["fid"]),row["target"]
        require(k in IDS and int(row["n"]) == 10787 and
                int(row["levels"]) == int(table[k,"html"]["levels"]), "equality scope")
        require((t.startswith("B") and int(t[1:]) in range(62)) or
                (t.startswith("F") and int(t[1:]) in IDS and int(t[1:]) < k), "equality target")
        require(t not in equal[k], "duplicate comparison")
        equal[k].append(t)
    for k, i in SAME.items():
        require("B"+str(i) in equal[k] and mapping[k-1]["relation"] == "same", "B3 control")
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["fid","name","relation","decision","available","levels","nonzero","nonzero_groups",
                     "max_group_share","early_nonzero","late_nonzero","equal_on_html","review"])
    for row in mapping:
        k = int(row["fid"])
        key = [k,row["name"],row["relation"],row["decision"]]
        if k not in IDS:
            writer.writerow(key+[""]*8+["excluded"])
            continue
        a = table[k,"all"]
        early,late = (float(table[k,name]["rate"]) for name in ("early","late"))
        flags = []
        if int(a["levels"]) <= 1:
            flags.append("constant")
        if int(a["active_groups"]) < 20:
            flags.append("sparse")
        if float(a["dominant"] or 0) >= .5:
            flags.append("concentrated")
        if abs(late-early) >= .10:
            flags.append("time")
        writer.writerow(key+[a["available"],a["levels"],a["active"],a["active_groups"],a["dominant"],
                             early,late,"|".join(equal[k]),"|".join(flags)])
    return buf.getvalue().encode("utf-8")


def verify_pairs(rows):
    references = {f"B{i}" for i in range(62)}
    references.update(x["family"][:3]+"."+x["feature"] for x in records(OUT/"tried.csv")
                      if x["family"][:3] in {"055","059","062","068","073"})
    expected = {(k,s) for k in IDS for s in references} | {(69,"F70")}
    require(len(rows) == len(expected) == 7907, "pair count")
    active = {int(x["fid"]):int(x["active"]) for x in records(OUT/"coverage.csv") if x["subset"] == "html"}
    overlap = {(int(x["fid"]),x["target"]) for x in records(OUT/"equality.csv")}
    previous = {"F70":active[70]}
    for x in rows:
        k,s = int(x["fid"]), x["reference"]
        require((k,s) in expected, "duplicate or missing key")
        expected.remove((k,s))
        a,b,c,d = [int(x[key]) for key in ("both","neither","only_f","only_old")]
        require(min(a,b,c,d) >= 0 and a+b+c+d == int(x["n"]) == 10787, "partition")
        require(a+c == active[k] and previous.setdefault(s,a+d) == a+d, "different support")
        identical = int(x["equal"])
        require(0 <= identical <= a+b, "equality")
        if s.startswith("B"):
            require(((k,s) in overlap) == (identical == 10787), "different B3 overlap")
        for key in ("only_f","only_old"):
            n,g,m = (int(x[key+e]) for e in ("","_groups","_max"))
            require(1 <= g <= min(n,8232) and 1 <= m <= n and m*g >= n if n else g == m == 0,
                    "group coverage")


def verify_replay(config, proof, builder, log_name):
    require(proof["private"] and proof["version"] > 0 and proof["dataset_version"] == 1, "source")
    with tempfile.TemporaryDirectory() as temp:
        job = Path(temp)/"job"
        builder(job,config["code"])
        code = (job/"audit.py").read_bytes()
        require(sha256(code).hexdigest() == proof["script_lf"], "kernel changed")
        require(proof["pull_windows"] in (proof["script_lf"],sha256(code.replace(b"\n",b"\r\n")).hexdigest()),
                "remote differs")
    log = (OUT/log_name).read_text(encoding="utf-8")
    require(config["info"]["join"] in log and "DONE" in log and config["code"] in log, "log")


def validate():
    require(__debug__, "do not disable assertions")
    proof = read(OUT/"sha256.json")
    expected = {"fields087.json","config087.json","kaggle-log.json","mapping.csv","history.csv",
                "tried.csv","b3.csv","summary.csv","equality.csv","coverage.csv",
                "paired-config.json","paired-log.json","pairs.csv"}
    require(set(proof["files"]) == expected and validate_files(OUT) == len(expected), "incomplete audit")
    config = read(OUT/"config087.json")
    require(config["info"] == read(OUT/"fields087.json") and config["spec"] == "30b94db", "manifest")
    require(config["fits"] == 0 and config["epochs"] is None and config["device"] == "CPU", "audit only")
    require([config[k] for k in ("rows","groups","html","attached","fields")] ==
            [10889,8321,10787,67,129], "scope")
    paired = read(OUT/"paired-config.json")
    require(all(paired[k] == v for k,v in config.items() if k not in {"code","seconds"}), "changed pilot")
    require(proof["dataset"] == proof["paired"]["dataset"], "different data")
    verify_replay(config, proof, build, "kaggle-log.json")
    verify_replay(paired, proof["paired"], build_pairs, "paired-log.json")
    verify_pairs(records(OUT/"pairs.csv"))
    require((OUT/"summary.csv").read_bytes() == summary(), "summary not reproducible")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        validate()
        print("087 OK, 87 runs, 70 definitions, 62 B3 fields, 67 measured, no model fitting")
    else:
        (OUT/"summary.csv").write_bytes(summary())
