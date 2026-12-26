"""Reconcile aggregate Kaggle evidence. Never download models or row predictions."""
import csv
import json
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys

from .history_082 import SEEDS, check_folds, records, require, read, validate_files
from .leakage_guard import ROLES, _digest

DIR = Path("reports/kaggle-083")
ROUTES = ("B1", "B3", "W50")
FOLDS = {(s, k) for s in SEEDS for k in range(1, 6)}
COUNTS = ("n", "positive", "negative", "tp", "fp", "tn", "fn")
STATS = ("recall", "fpr", "precision", "macro_f1", "ap", "auc", "brier", "ece")


def by(rows, *keys):
    data = {tuple(r[k] if k not in ("seed", "fold", "iteration") else int(r[k])
                  for k in keys): r for r in rows}
    require(len(data) == len(rows), "duplicate records")
    return data


def reconcile(folder):
    cfg = read(folder / "config083.json")
    reference = read(Path("reports/kaggle-082/config082.json"))
    require(cfg["revision"] == reference["revision"] and cfg["split_hash"] == reference["split"]
            and cfg["seals"] == 75 and cfg["splits"] == 25, "wrong config")
    path = folder / "pins.jsonl"
    require(sha256(path.read_bytes()).hexdigest() == cfg["pin_file_sha"], "changed pins")
    pins = by([json.loads(l) for l in path.read_text().splitlines()], "name")
    logs = "".join(row["data"] for row in read(folder / "kaggle-log.json"))
    require(logs.count("LOCK BEFORE HELD") == 25 and "75 verified thresholds" in logs,
            "missing Kaggle log evidence")
    check_folds(folder)
    seals = read(folder / "cuts.json")
    rows = by(records(folder / "folds.csv"), "seed", "fold", "route", "part")
    splits = by(records(folder / "splits.csv"), "seed", "fold", "role")
    old = by(records(Path("reports/kaggle-073/splits.csv")), "seed", "fold", "role")
    proofs = {(p["seed"], p["fold"]): p for p in read(Path("reports/kaggle-082/proofs.json"))
              if p["grouping"] == "bridge"}
    require(len(pins) == 25 and len(seals) == 75 and len(rows) == 150 and
            len(splits) == 100, "coverage")
    loss = by(records(folder / "loss.csv"), "seed", "fold", "iteration")
    fits = by(records(folder / "history.csv"), "seed", "fold")
    require(set(fits) == FOLDS and set(loss) == {(s, k, i) for s, k in FOLDS
                                                for i in range(1, 181)}, "incomplete fits")
    for s, k in FOLDS:
        for role in ROLES:
            entry = splits[s, k, role]
            proof = proofs[s, k]["roles"][role]
            require(entry["sha256"] == old[s, k, role]["sha256"] and
                    all(str(v) == entry[key] for key, v in proof.items()), "role mismatch")
        rec = pins[f"{s}-{k}",]
        lock = next(line for line in logs.splitlines() if line.startswith(f"LOCK BEFORE HELD {s}-{k} "))
        require(all(v in lock for v in rec["pins"].values()), "log pins mismatch")
        h = rec["files"]
        require(h["B1"] == cfg["root_sha"], "different root")
        for route in ROUTES:
            pin = rec["pins"][route]
            require(seals[pin]["split"] == proofs[s, k], "foreign proof")
            model = _digest([h["B1"], h["B3"], "mean-50-50"]) if route == "W50" else h[route]
            cal = (_digest([h["cal1"], h["cal3"], rec["pins"]["B1"]])
                   if route == "W50" else h["cal"+route[-1]])
            for part in ("tune", "held"):
                r = rows[s, k, route, part]
                require(r["cut_sha256"] == pin and r["model_sha"] == model and
                        r["calibration_sha"] == cal and int(r["budget_per_mille"]) == 15, "foreign cut")
                require(r["n"] == splits[s, k, part]["html" if route == "B3" else "n"], "coverage")
                if route == "W50":
                    require(r["fallback_pin"] == rec["pins"]["B1"] and
                            r["missing_fp"] == rows[s, k, "B1", part]["missing_fp"], "bad fallback")
                if part == "tune":
                    cap = (15*int(r["negative"])-1)//1000
                    require(int(r["tune_cap"]) == cap and int(r["fp"]) <= cap, "tune FP limit")
    metrics = by(records(folder / "metrics.csv"), "seed", "route", "subset")
    for s in SEEDS:
        for route in ROUTES:
            r = metrics[s, route, "html" if route == "B3" else "all"]
            for key in COUNTS:
                require(int(r[key]) == sum(int(rows[s, k, route, "held"][key])
                                           for k in range(1, 6)), "unmatched totals")
                if route != "B3":
                    require(int(r[key]) == sum(int(metrics[s, route, t][key])
                                               for t in ("html", "missing")), "fallback counts")
                    require(metrics[s, route, "missing"][key] == metrics[s, "B1", "missing"][key],
                            "fallback changed")
    return rows, metrics


def summary(folder):
    folds, metrics = reconcile(folder)
    out = []
    for route, subset in sorted({(r, t) for _, r, t in metrics}):
        sample = [metrics[s, route, subset] for s in SEEDS]
        rates = {k: mean(float(r[k]) for r in sample) if all(r[k] for r in sample) else None
                 for k in COUNTS + STATS}
        info = dict(route=route, subset=subset, **rates)
        if subset == ("html" if route == "B3" else "all"):
            held = [folds[s, k, route, "held"] for s, k in sorted(FOLDS)]
            info.update(pass80_seeds=sum(r["pass80"] == "True" for r in sample),
                        pass90_seeds=sum(r["pass90"] == "True" for r in sample),
                        pass80_folds=sum(r["pass80"] == "True" for r in held),
                        high_fpr_folds=sum(50*int(r["fp"]) >= int(r["negative"]) for r in held),
                        worst_fold_fpr=max(float(r["fpr"]) for r in held),
                        threshold_min=min(float(r["threshold"]) for r in held),
                        threshold_max=max(float(r["threshold"]) for r in held))
        out.append(info)
    return out


def plot(folder):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    rows = [r for r in records(folder / "folds.csv") if r["part"] == "held" and r["route"] == "W50"]
    loss = by(records(folder / "loss.csv"), "seed", "fold", "iteration")
    curves = np.array([[float(loss[s, k, i]["logloss"]) for i in range(1, 181)] for s, k in sorted(FOLDS)])
    ink, teal, orange, purple = "#152c47", "#007566", "#ba4819", "#684ba5"
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.8, 5.6))
    fig.subplots_adjust(top=.76, left=.065, bottom=.21, right=.97, wspace=.25)
    fig.text(.033, .895, "083    /    ROOT     •     Đánh giá trên 25 fold", fontsize=19, weight="bold", color=ink)
    for ax in (a, b):
        ax.spines[:].set_visible(False)
        ax.grid(axis="y", color="#dbe4ed", linewidth=.8)
        ax.tick_params(colors=ink, length=0, pad=5)
        ax.set_axisbelow(True)
    a.set_title("W50   ·   Mỗi chấm là một fold", loc="left", color=ink, pad=13, weight="bold")
    a.set(xlim=(0, 3), ylim=(74, 96), xlabel="FPR (%)", ylabel="Recall (%)")
    a.axvspan(0, 2, ymin=6/22, color="#e9f6f1")
    a.axvline(2, color=orange, ls="--", lw=1)
    a.axhline(80, color=purple, ls="--", lw=1)
    a.axhline(90, color=teal, ls=":", lw=1)
    for r in rows:
        x, y = 100*float(r["fpr"]), 100*float(r["recall"])
        a.scatter(x, y, s=62, color=orange if x >= 2 else purple if y < 80 else teal,
                  edgecolor="white", linewidth=.8, zorder=3)
    a.text(.09, 94, "Đạt 16/25", color=teal, weight="bold")
    a.text(2.06, 75, "5 vượt FPR", color=orange, fontsize=9)
    a.text(.09, 75, "4 thiếu Recall", color=purple, fontsize=9)
    b.set_title("B3   ·   Log loss trên learn", loc="left", color=ink, pad=13, weight="bold")
    steps = np.arange(1, 181)
    b.fill_between(steps, curves.min(0), curves.max(0), color="#afcedf", label="Nhỏ nhất – lớn nhất")
    b.plot(steps, curves.mean(0), color="#175782", linewidth=2, label="Trung bình 25 fold")
    b.set(xlabel="Vòng lặp CatBoost", xlim=(1, 180), ylim=(0, .7), xticks=[1, 30, 60, 90, 120, 150, 180])
    b.legend(frameon=False)
    fig.text(.034, .04, "Vùng xanh đạt Recall ≥ 80% và FPR < 2%. Đường chấm ở 90% là mục tiêu nghiên cứu. Năm seed dùng lại cùng pilot.", color=ink, fontsize=10)
    fig.savefig(folder / "diagnostics.png", dpi=150)
    plt.close(fig)


def main():
    rows = summary(DIR)
    if "--check" in sys.argv:
        require(validate_files(DIR) >= 10, "missing evidence")
        require(records(DIR / "summary.csv") == [
            {k: "" if row.get(k) is None else str(row[k]) for k in rows[0]} for row in rows],
            "summary changed")
    else:
        plot(DIR)
        with (DIR / "summary.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    print("083 OK | 100 roles | 75 paired cuts | 4500 CatBoost iterations")


if __name__ == "__main__":
    main()
