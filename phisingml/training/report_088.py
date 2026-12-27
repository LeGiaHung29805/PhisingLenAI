"""Verify role proofs, deltas and loss trajectories, then render aggregate tables."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
from statistics import mean
import io
import json
import math
from tempfile import TemporaryDirectory

from .history_082 import check_folds, read, require, validate_files
from .stage_088 import build


def readcsv(path, name):
    with (path/(name+".csv")).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def index(rows, *cols):
    m = {tuple(row[c] for c in cols):row for row in rows}
    require(len(m) == len(rows), "duplicate key")
    return m


def csv_bytes(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode("utf-8")


def aggregate(root):
    config = read(root/"config.json")
    seeds = [str(i) for i in config["seeds"]]
    arms = config["recipe"]
    require(seeds == ["47","147","247","347","447"] and list(arms)[0]=="base", "seeds")
    require(config["pins"] == len(arms)*75 and config["fittings"] == len(arms)*25, "job scope")
    require(config["budget_per_mille"] == 15 and config["device"]=="CPU", "settings")
    prior = Path("reports/kaggle-083")
    reference = index(readcsv(prior,"metrics"),"seed","route","subset")
    require(readcsv(root,"splits") == readcsv(prior,"splits"), "foreign membership")
    change = index(readcsv(root,"changes"),"arm","seed","route","subset")
    boot = index(readcsv(root,"bootstrap"),"arm","route")
    baseline = index(readcsv(root/"base","metrics"),"seed","route","subset")
    rows, slices = [], []
    for arm, keys in arms.items():
        folder = root/arm
        check_folds(folder)
        folds = readcsv(folder,"folds")
        pins = read(folder/"cuts.json")
        lock = [json.loads(line) for line in (folder/"pins.jsonl").read_bytes().splitlines()]
        require(len(pins)==75 and len(lock)==25 and len(folds)==150 and
                set(pins)=={v for x in lock for v in x["pins"].values()}==
                {x["cut_sha256"] for x in folds}, "missing evidence")
        byfold = index(folds,"part","route","seed","fold")
        for row in folds:
            if row["part"]=="tune":
                require(int(row["fp"])<=int(row["tune_cap"]), "overspent")
            if row["route"]=="W50":
                require(row["fallback_pin"]==byfold[row["part"],"B1",row["seed"],row["fold"]]["cut_sha256"],
                        "wrong fallback")
        hist = index(readcsv(folder,"history"),"seed","fold")
        losses = index(readcsv(folder,"loss"),"seed","fold","iteration")
        require(len(hist)==25 and len(losses)==4500, "missing iterations")
        for seed in seeds:
            for k in map(str,range(1,6)):
                require(hist[seed,k]["trees"]=="180" and
                        all(math.isfinite(float(losses[seed,k,str(i)]["logloss"])) for i in range(1,181)),
                        "incomplete fit")
        metrics = index(readcsv(folder,"metrics"),"seed","route","subset")
        require(set(metrics)==set(baseline),"different populations")
        all_stats = {}
        for (seed,key,tag), result in metrics.items():
            before = baseline[seed,key,tag]
            for count in ("n","positive","negative"):
                require(before[count]==result[count],"different sample")
            if key!="B1":
                delta = change[arm,seed,key,tag]
                require(int(result["tp"])-int(before["tp"]) == int(delta["rescued"])-int(delta["lost"]) and
                        int(result["fp"])-int(before["fp"]) == int(delta["added_fp"])-int(delta["fixed_fp"]),
                        "mismatched pairs")
            if tag==("html" if key=="B3" else "all"):
                for col in ("tp","fp","tn","fn"):
                    require(int(result[col]) == sum(int(byfold["held",key,seed,str(f)][col]) for f in range(1,6)),
                            "held totals")
                    if arm=="base" or key=="B1":
                        require(reference[seed,key,tag][col]==result[col],"083 drift")
        for key in ("B1","B3","W50"):
            tag = "html" if key=="B3" else "all"
            focus = [metrics[s,key,tag] for s in seeds]
            held = [x for x in folds if x["route"]==key and x["part"]=="held"]
            require(len(held)==25,"fold count")
            def avg(col):
                return mean(float(x[col]) for x in focus)
            row = dict(arm=arm,route=key,features="|".join(keys),**{c:avg(c) for c in
                "n tp fp tn fn recall fpr precision macro_f1 ap auc brier ece".split()},
                violations=sum(50*int(f["fp"]) >= int(f["negative"]) for f in held),
                pass90=sum(f["pass90"]=="True" for f in held))
            if key=="B1":
                if arm=="base":
                    all_stats[key] = row
                continue
            row.update({k:float(v) for k,v in boot[arm,key].items() if k not in ("arm","route")})
            for subset in sorted({z for _,r,z in metrics if r==key}):
                current = [metrics[s,key,subset] for s in seeds]
                differ = [change[arm,s,key,subset] for s in seeds]
                z = dict(arm=arm,route=key,subset=subset,groups=differ[0]["groups"])
                z.update({k:mean(float(x[k]) for x in current) for k in ("n","positive","negative","tp","fp","tn","fn")})
                z.update({k:mean(float(x[k]) for x in differ) for k in
                          ("rescued","lost","added_fp","fixed_fp","rescued_groups","lost_groups",
                           "added_fp_groups","fixed_fp_groups")})
                z.update(delta_tp=z["rescued"]-z["lost"],delta_fp=z["added_fp"]-z["fixed_fp"])
                slices.append(z)
                if tag==subset:
                    row.update({k:z[k] for k in ("rescued","lost","added_fp","fixed_fp","delta_tp","delta_fp")})
                if subset in ("login","payment","without_largest","early","late"):
                    for k in ("delta_tp","delta_fp"):
                        row[subset+"_"+k]=z[k]
            row["up_seeds"]=sum(int(x["tp"])>int(baseline[x["seed"],key,tag]["tp"]) for x in focus)
            all_stats[key] = row
        if arm=="base":
            violations=all_stats["W50"]["violations"]
        x = all_stats["W50"]
        x["screen"] = x["delta_tp"] > 0 and x["delta_fp"]<=0 and x["violations"]<=violations and x["login_delta_fp"]<=0
        rows.extend(all_stats.values())
    uniform = [dict.fromkeys(max(rows,key=len),"") | row for row in rows]
    return csv_bytes(uniform),csv_bytes(slices)


def forward_check(root, cfg):
    sub = root/"forward"
    check_folds(sub)
    count = cfg["forward_fits"]
    arms = cfg["recipe"] | read(Path(__file__).with_name("arms_091.json"))["forward_extra"]
    seals = read(sub/"cuts.json")
    rows = readcsv(sub,"folds")
    history = readcsv(sub,"history")
    trace = [json.loads(r) for r in (sub/"pins.jsonl").read_bytes().splitlines()]
    require({v["pin"] for v in trace} == set(seals) == {r["cut_sha256"] for r in rows}, "time pins")
    require(len(seals)==count==len(history)==len(trace)==5*len(arms),"time scope")
    require(len(readcsv(sub,"loss"))==180*count and len(rows)==2*count,"time fits")
    for s in seals.values():
        require(s["split"]["grouping"]=="bridge-time-20250601" and s["cut"]["route"]=="B3","time split")
    require(all(int(x["fp"])*1000<15*int(x["negative"]) for x in rows if x["part"]=="tune"),"time budget")
    for seed in cfg["seeds"]:
        split_ids = {r["split_sha256"] for r in rows if r["seed"]==str(seed)}
        require(len(split_ids)==1,"time roles")
    summary = []
    for key in arms:
        choices = [r for r in rows if r["arm"]==key and r["part"]=="held"]
        require(len(choices)==5 and len({r["seed"] for r in choices})==5,"time coverage")
        summary.append(dict(arm=key,**{k:mean(float(x[k]) for x in choices)
                       for k in ("n","positive","negative","tp","fp","tn","fn","recall","fpr","ap","auc")},
                       violations=sum(50*int(x["fp"])>=int(x["negative"]) for x in choices)))
    return csv_bytes(summary)


def check(run, write=False):
    root = Path("reports/kaggle-"+run)
    cfg = read(root/"config.json")
    require(cfg["run"]==run,"wrong run")
    summary, slices = aggregate(root)
    if run=="091":
        future = forward_check(root,cfg)
        if write:
            (root/"time.csv").write_bytes(future)
        else:
            require((root/"time.csv").read_bytes()==future,"chronology")
            require(validate_files(root/"forward")==6,"forward files")
    if write:
        (root/"summary.csv").write_bytes(summary)
        (root/"slices.csv").write_bytes(slices)
        return
    require(summary==(root/"summary.csv").read_bytes() and slices==(root/"slices.csv").read_bytes(),"summary")
    proof = read(root/"sha256.json")
    require(proof["private"] and proof["kernel"] and proof["version"] and
            cfg["commit"] == proof["commit"],"run metadata")
    require("DONE "+run in (root/"kaggle-log.json").read_text(encoding="utf-8"), "completion")
    for path in (root,*[root/key for key in cfg["recipe"]]):
        expected = {p.name for p in path.iterdir() if p.is_file() and p.name not in (".gitattributes","sha256.json")}
        require(set(read(path/"sha256.json")["files"]) == expected and validate_files(path)==len(expected),"manifest")
    with TemporaryDirectory() as tmp:
        job = Path(tmp)/"train"
        build(job,cfg["commit"],run)
        raw = (job/"train.py").read_bytes()
        require(sha256(raw).hexdigest()==proof["script_lf"] and proof["pull_windows"] in
                (proof["script_lf"],sha256(raw.replace(b"\n",b"\r\n")).hexdigest()),"script changed")
    print(run,"OK",cfg["pins"],"cuts",cfg["fittings"],"B3 fits",cfg["seconds"],"seconds")


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("run")
    parser.add_argument("--check",action="store_true")
    args = parser.parse_args()
    check(args.run,not args.check)
