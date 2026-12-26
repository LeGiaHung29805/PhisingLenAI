"""Audit aggregate outputs against independently committed 077, 073 and 083 counts."""
import csv
import math
from pathlib import Path
from statistics import mean
import sys

from .history_082 import read, records, require, validate_files, SEEDS
from .report_083 import by, FOLDS, ROUTES, COUNTS, STATS

DIR84 = Path("reports/kaggle-084")
KEY = ("seed", "fold", "route")
EVENTS = ("tp_saved", "tp_lost", "fp_added", "fp_fixed", "tp_common", "fp_common")


def compare(row, old, new):
    require(int(old["n"]) == int(new["n"]) == int(row["n"]), "population")
    for col, gain, loss in (("tp", "tp_saved", "tp_lost"), ("fp", "fp_added", "fp_fixed")):
        common = int(row[col+"_common"])
        require(common + int(row[gain]) == int(new[col]) and
                common + int(row[loss]) == int(old[col]), "paired totals")


def verify(folder):
    previous = Path("reports/kaggle-077")
    current = Path("reports/kaggle-083")
    base = read(current / "config083.json")
    cfg = read(folder / "config084.json")
    require(cfg["fits"] == 0 and cfg["paired_rows"] == 54445 and cfg["verified_pins"] == 75
            and cfg["files"]["paired083.npz"] == base["paired_sha"]
            and cfg["split_hash"] == base["split_hash"] and cfg["revision"] == base["revision"],
            "unexpected source")
    require(records(folder / "splits.csv") == records(current / "splits.csv"), "membership")
    old = by([r for r in records(previous / "folds.csv") if r["arm"] == "ROOT"] +
             [r for r in records(Path("reports/kaggle-073/folds.csv"))
              if r["level"] == "pilot" and r["route"] == "B3"], *KEY)
    latest = by(records(current / "folds.csv"), *KEY, "part")
    changes = by(records(folder / "changes.csv"), *KEY)
    diag = by(records(folder / "diagnosis.csv"), *KEY[:2])
    strata = by(records(folder / "strata.csv"), *KEY[:2], "stratum")
    sims = by(records(folder / "sensitivity.csv"), *KEY[:2], "mode")
    require(len(diag) == 25 and len(changes) == 75 and len(strata) == 100 and len(sims) == 50,
            "missing folds")
    for s, k in FOLDS:
        for route in ROUTES:
            r = changes[s, k, route]
            compare(r, old[s, k, route], latest[s, k, route, "held"])
            require(float(r["replay_abs"]) <= 1e-10 and
                    int(r["changed"]) == sum(int(r[c]) for c in EVENTS[:4]), "replay")
        d = diag[s, k]
        t, h = (latest[s, k, "W50", p] for p in ("tune", "held"))
        require(d["tune_fp"] == t["fp"] and d["held_fp"] == h["fp"] and
                d["new_cut"] == h["threshold"] and d["old_cut"] == old[s, k, "W50"]["threshold"]
                and int(d["flagged"]) == int(50*int(h["fp"]) >= int(h["negative"])), "wrong decision")
        cells = [v for (a, b, _), v in strata.items() if (s, k) == (a, b)]
        require(len(cells) == 4 and math.isclose(sum(float(z["mix_pp"])+float(z["within_pp"])
                                                      for z in cells),
                (float(h["fpr"])-float(t["fpr"]))*100, abs_tol=1e-10), "FPR decomposition")
        for part, r in (("held", h), ("tune", t)):
            for metric, suffix in (("negative", "neg"), ("fp", "fp")):
                require(sum(int(z[part+"_"+suffix]) for z in cells) == int(r[metric]), "strata")
            a = sims[s, k, part+"_groups"]
            require(a["reps"] == "1000" and a["over"] == d[part+"_over"], "sensitivity")
    require(sum(int(d["flagged"]) for d in diag.values()) == 5, "flag count")
    limits = by(records(folder / "boundary.csv"), *KEY)
    require(len(limits) == 75, "missing tune replay")
    for key, r in limits.items():
        t = latest[key+("tune",)]
        missing = int(t["tp"])-int(r["replay_tp"])
        require(t["tp"] == r["original_tp"] and t["fp"] == r["original_fp"] == r["replay_fp"]
                and float(r["cut_gap"]) <= 1e-12 and float(r["max_gap"]) <= 1e-12 and
                (not missing or 0 < missing == int(r["just_below"])), "unexplained drift")
    current_metrics = by(records(current / "metrics.csv"), "seed", "route", "subset")
    prior = by([r for r in records(previous / "metrics.csv") if r["arm"] == "ROOT"],
               "seed", "route", "subset")
    results = by(records(folder / "metrics.csv"), "seed", "route", "subset", "version")
    pairs = by(records(folder / "paired.csv"), "seed", "route", "subset")
    require(len(pairs) == len(current_metrics) == 95 and len(results) == 190, "incomplete pairs")
    for key, ref in current_metrics.items():
        a, b = results[key+("077",)], results[key+("083",)]
        compare(pairs[key], a, b)
        for col in COUNTS:
            require(b[col] == ref[col], "083 counts")
            if key in prior and col in prior[key]:
                require(a[col] == prior[key][col], "077 counts")
    for s in SEEDS:
        for route in ROUTES:
            group = pairs[s, route, "html" if route == "B3" else "all"]
            for col in EVENTS:
                require(int(group[col]) == sum(int(changes[s, k, route][col]) for k in range(1, 6)),
                        "seed-pair mismatch")
    for row in records(folder / "intervals.csv"):
        route, subset, metric = row["route"], row["subset"], row["metric"]
        for version, col in (("077", "old_pct"), ("083", "new_pct")):
            value = mean(float(results[s, route, subset, version][metric]) for s in SEEDS)
            require(math.isclose(100*value, float(row[col]), abs_tol=1e-10)
                    and row["reps"] == "2000", "paired bootstrap estimate")
    unique = by(records(folder / "unique.csv"), "route", "event")
    for (route, event), row in unique.items():
        count = int(row["occurrences"])
        require(count == sum(i*int(row[f"times_{i}"]) for i in range(1, 6))
                and int(row["rows"]) == sum(int(row[f"times_{i}"]) for i in range(1, 6)), "frequency")
        if event in EVENTS:
            require(count == sum(int(changes[s, k, route][event]) for s, k in FOLDS), "paired events")
    return results, pairs


def summary(folder):
    results, pairs = verify(folder)
    for route, subset in sorted({key[1:] for key in pairs}):
        item = dict(route=route, subset=subset)
        for version in ("077", "083"):
            for col in COUNTS+STATS:
                item[f"{col}_{version}"] = mean(float(results[s, route, subset, version][col]) for s in SEEDS)
        for col in EVENTS:
            item[col] = mean(int(pairs[s, route, subset][col]) for s in SEEDS)
        yield item


def plot(folder):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    flagged = [r for r in records(folder / "diagnosis.csv") if r["flagged"] == "1"]
    keys = [f"{r['seed']} / {r['fold']}" for r in flagged]
    y = np.arange(len(keys))[::-1]
    def col(key):
        return np.array([float(r[key]) for r in flagged])
    colors = ["#00776d", "#b6451b", "#325f95", "#94b6d1"]
    ink = "#112843"
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.8, 5.6))
    fig.subplots_adjust(top=.74, left=.092, bottom=.23, right=.958, wspace=.23)
    fig.text(.036, .902, "084    /    W50     •     Năm fold có FPR vượt 2%", weight="bold", color=ink, fontsize=19)
    fig.text(.036, .834, "Mỗi hàng ứng với một cặp seed / fold. Các phép thử giữ nguyên mô hình và hiệu chuẩn.", color=ink, fontsize=11)
    for ax in (a, b):
        ax.spines[:].set_visible(False)
        ax.tick_params(colors=ink, length=0, pad=5)
        ax.set_axisbelow(True)
        ax.set_yticks(y, keys)
        ax.grid(axis="x", color="#dbe4ed", linewidth=.8)
        ax.set_ylim(-.55, 4.55)
    a.set_title("FPR của 083 (%)", loc="left", pad=12, color=ink, weight="bold")
    a.set_xlim(0, 3.05)
    a.axvline(2, color=ink, linestyle="--", linewidth=1)
    left, right = col("tune_fpr")*100, col("held_fpr")*100
    a.hlines(y, left, right, color="#93a9b9", linewidth=2)
    for values, name, color in zip([left, right], ["Chọn ngưỡng", "Chấm ngoài fold"], colors):
        a.scatter(values, y, color=color, s=60, zorder=3, label=name)
        for i, z in zip(y, values):
            a.text(z+(.09 if color == colors[1] else -.09), i, f"{z:.2f}".replace(".", ","),
                   va="center", ha="left" if color == colors[1] else "right", color=color, weight="bold")
    b.set_title("Độ lệch chuẩn FPR (điểm phần trăm)", loc="left", pad=12, color=ink, weight="bold")
    for i, (key, name) in enumerate([("tune_sd_pp", "Đổi nhóm chọn ngưỡng"), ("held_sd_pp", "Đổi nhóm chấm")]):
        bars = b.barh(y+(.17 if i == 0 else -.17), col(key), height=.3, color=colors[i+2], label=name)
        b.bar_label(bars, labels=[f"{v:.2f}".replace(".", ",") for v in col(key)], padding=5, color=ink)
    b.set_xlim(0, max(col("tune_sd_pp").max(), col("held_sd_pp").max())*1.2)
    for ax in (a, b):
        ax.legend(loc="upper center", bbox_to_anchor=(.5, -.10), ncol=2, frameon=False, fontsize=10)
    fig.text(.036, .036, "Mỗi phép thử lấy mẫu lại theo nhóm 1.000 lần. Độ lệch chuẩn lớn hơn cho thấy FPR nhạy hơn với cách lấy mẫu.", fontsize=10, color=ink)
    fig.savefig(folder / "diagnostics.png", dpi=135)
    plt.close(fig)


if __name__ == "__main__":
    rows = list(summary(DIR84))
    if "--check" in sys.argv:
        require(validate_files(DIR84) >= 13, "manifest")
        require(records(DIR84 / "summary.csv") == [{k: str(v) for k, v in row.items()} for row in rows],
                "summary mismatch")
    else:
        plot(DIR84)
        with (DIR84 / "summary.csv").open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    print("084 OK | 54,445 held pairs | 75 route-folds | 5 FPR violations")
