"""Reconcile sealed replays and compare archived cross-source counts, not external examples."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from .history_082 import read, require, validate_files
from .report_083 import DIR as OLD

DIR = Path("reports/kaggle-085")
HIST = Path("reports/kaggle-076")
COMP = Path("reports/kaggle-075b")
COUNTS = ["n", "positive", "negative", "tp", "fp", "fn", "tn"]
RATES = ["recall", "fpr", "precision", "macro_f1", "ap", "auc", "brier", "ece"]


def csv(folder, name):
    return pd.read_csv(folder / (name+".csv"))


def decompose(left, right, event, base, minimum=20):
    """Changes on supported cells only, using the original source rates as reference."""
    overlap = left.index.intersection(right.index)
    keep = overlap[(left.loc[overlap, base] >= minimum) & (right.loc[overlap, base] >= minimum)]
    result = {"shared": len(keep), "left_coverage": left.loc[keep, base].sum()/left[base].sum(),
              "right_coverage": right.loc[keep, base].sum()/right[base].sum()}
    if len(keep):
        a, b = left.loc[keep], right.loc[keep]
        u, v = a[base]/a[base].sum(), b[base]/b[base].sum()
        p, q = a[event]/a[base], b[event]/b[base]
        mix = 100*((v-u)*p).sum()
        within = 100*(v*(q-p)).sum()
        delta = 100*(b[event].sum()/b[base].sum()-a[event].sum()/a[base].sum())
        require(abs(delta-mix-within) < 1e-9, "source decomposition")
        result.update(delta_pp=delta, mix_pp=mix, within_pp=within)
    return result


def historical():
    require(validate_files(HIST) == 9 and validate_files(COMP) == 7, "source archives")
    cells = csv(HIST, "cells").query("route == 'B1_022'").copy()
    cells["positive"] = cells.tp+cells.fn
    cells["negative"] = cells.fp+cells.tn
    contrasts = []
    for bins, rows in cells.groupby("bins"):
        a, b = (rows[rows.source == key].set_index("cell") for key in ("validation", "uci"))
        for metric, num, den in (("recall", "tp", "positive"), ("fpr", "fp", "negative")):
            contrasts.append(dict(bins=bins, metric=metric, **decompose(a, b, num, den)))
    metrics = csv(HIST, "metrics")
    outer = csv(COMP, "summary075").query("subset=='html'")
    items = []
    for route in ("B1_022", "W50", "W073"):
        for source in (("validation", "uci") if route == "B1_022" else ("all",)):
            m = metrics[(metrics.route == route) & (metrics.source == source)]
            require(len(m) == (1 if route == "B1_022" else 5), "reference missing")
            items.append(dict(route=route, source="pilot_html" if source == "all" else source,
                              **m[["n", "tp", "fp", "tn", "fn", "recall", "fpr"]].mean()))
        r = outer[outer.route == ("W50_073" if route == "W073" else route)]
        require(len(r) == 1, "external reference missing")
        items.append(dict(route=route, source="comp075b_html",
                          **r[["n", "tp", "fp", "tn", "fn", "recall", "fpr"]].iloc[0]))
    return {"source_support": pd.DataFrame(contrasts), "source_results": pd.DataFrame(items),
            "source_cells": cells[["source", "bins", "cell", *COUNTS, "recall", "fpr"]]}


def aggregate_probes(rows):
    keys = ["mode", "route", "subset", "seed", "rep"]
    cols = ["n", "positive", "negative", "eligible", "changed", "delta_sum", "abs_sum",
            "tp_saved", "tp_lost", "fp_added", "fp_fixed", "fp_common", "tp_common"]
    require((rows.groupby(keys).size() == 5).all(), "missing probe fold")
    require((rows.changed == rows.tp_saved+rows.tp_lost+rows.fp_added+rows.fp_fixed).all(),
            "changes not paired")
    z = rows.groupby(keys)[cols].sum().reset_index()
    require((z[z.subset == "html"].n == 10787).all(), "probe coverage")
    for key, numerator in (("delta_score", z.delta_sum), ("mean_abs_delta", z.abs_sum),
                           ("flip", z.changed), ("eligible_share", z.eligible)):
        z[key] = numerator/z.n
    z["delta_recall_pp"] = 100*(z.tp_saved-z.tp_lost)/z.positive.replace(0, np.nan)
    z["delta_fpr_pp"] = 100*(z.fp_added-z.fp_fixed)/z.negative.replace(0, np.nan)
    return z.drop(columns=["rep", "seed", "delta_sum", "abs_sum"]).groupby(keys[:3]).mean().reset_index()


def summaries(folder):
    cfg = read(folder / "config085.json")
    ref = read(OLD / "config083.json")
    require(cfg["pins"] == 75 and cfg["fits"] == 0 and cfg["held_rows"] == 54445 and
            cfg["source"] == ref["commit"] and cfg["revision"] == ref["revision"] and
            cfg["split_hash"] == ref["split_hash"] and cfg["files"]["paired083.npz"] == ref["paired_sha"],
            "source mismatch")
    pd.testing.assert_frame_equal(csv(folder, "splits"), csv(OLD, "splits"))
    key = ["seed", "fold", "route"]
    ref_folds = csv(OLD, "folds").query("part=='held'").rename(columns={"cut_sha256": "pin"})
    r = csv(folder, "replay")
    require(len(r) == 75 and r.max_abs.max() <= 1e-10, "held drift")
    cols = ["n", "tp", "fp", "pin"]
    pd.testing.assert_frame_equal(ref_folds.set_index(key)[cols].sort_index(), r.set_index(key)[cols].sort_index())
    keys = ["route", "subset"]
    per_seed = csv(folder, "metrics")
    index = [*keys, "seed"]
    old = csv(OLD, "metrics").set_index(index).sort_index()
    now = per_seed.set_index(index).sort_index()
    pd.testing.assert_frame_equal(old[COUNTS+RATES], now.loc[old.index, COUNTS+RATES])
    require((per_seed.groupby(keys).size() == 5).all(), "missing seed")
    cohorts = csv(folder, "coverage")
    require(cohorts.loc[cohorts.subset.str.startswith("cell_"), "n"].sum() == 10787,
            "nonexclusive cohorts")
    support = csv(folder, "support")
    require(len(support) == 1600 and (support.groupby(["seed", "fold"]).n.sum() == 10787).all(),
            "role support")
    summary = per_seed.groupby(keys)[COUNTS+RATES].mean().reset_index()
    summary = summary.merge(cohorts.drop(columns=["n", "positive", "negative"]), on="subset", validate="m:1")
    matched = csv(folder, "matched").groupby(keys).mean(numeric_only=True).drop(columns="seed").reset_index()
    require(len(matched) == 9, "missing conditional AUC")
    probes = aggregate_probes(csv(folder, "probe"))
    require(len(probes) == 17*9, "probe coverage")
    return {**historical(), "summary": summary, "influence": probes, "conditional": matched}


def chart(folder, frames):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    data = frames["summary"]
    w = data[data.route == "W50"].set_index("subset")
    ids = ["cell_08", "cell_09", "cell_12", "cell_13"]
    sample = w.loc[ids]
    labels = ["Gốc, không miền con", "Gốc, có miền con",
              "Ngoài gốc, không miền con", "Ngoài gốc, có miền con"]
    ink, teal, orange = "#142c45", "#00776d", "#bb4e1f"
    fig, (a, b) = plt.subplots(1, 2, figsize=(13.6, 5.1))
    fig.subplots_adjust(top=.73, bottom=.19, left=.22, right=.965, wspace=.18)
    fig.text(.03, .898, "085     /     W50 trên các trang HTTPS không có query", color=ink,
             fontsize=18, weight="bold")
    fig.text(.03, .823, "Pilot đủ HTML, trung bình 5 seed. Miền con tính cả www. Số bên phải thanh là tỷ lệ và mẫu số của từng lớp.",
             color=ink, fontsize=10.5)
    for i, (ax, col, support, title, limit, threshold) in enumerate([
            (a, "recall", "positive", "Recall trên trang phishing", 124, 80),
            (b, "fpr", "negative", "FPR trên trang hợp lệ", 10.5, 2)]):
        vals = 100*sample[col].to_numpy()
        y = np.arange(4)[::-1]
        colors = [orange if (v >= threshold if i else v < threshold) else teal for v in vals]
        bars = ax.barh(y, vals, height=.52, color=colors)
        ax.set_axisbelow(True)
        ax.set_title(title, loc="left", fontweight="bold", color=ink, fontsize=12, pad=12)
        ax.spines[:].set_visible(False)
        ax.set_xlim(0, limit)
        ticks = [0, 20, 40, 60, 80, 100] if not i else [0, 2, 4, 6, 8, 10]
        ax.set_xticks(ticks, [str(v)+"%" for v in ticks])
        ax.set_yticks(y, labels if not i else [""]*4)
        ax.tick_params(colors=ink, length=0, pad=6)
        ax.grid(axis="x", color="#e3e9ef")
        ax.axvline(threshold, color=ink, ls="--", lw=1, zorder=0)
        for height, v, n in zip(y, vals, sample[support]):
            txt = f"{v:.2f}%".replace(".", ",")+"  ("+f"{int(n):,}".replace(",", ".")+")"
            ax.text(v+limit*.014, height, txt, va="center", fontsize=9.5, weight="bold", color=ink,
                    bbox=dict(facecolor="white", edgecolor="none", pad=.5))
    fig.text(.03, .045, "Đường đứt đánh dấu Recall 80% và FPR 2%. Màu cam chỉ nhóm chưa đạt chỉ tiêu tương ứng.",
             color=ink, fontsize=10)
    fig.savefig(folder / "diagnostics.png", dpi=135)
    plt.close(fig)


def main():
    check = "--check" in sys.argv
    if check:
        require(validate_files(DIR) >= 20, "incomplete evidence")
    frames = summaries(DIR)
    if not check:
        chart(DIR, frames)
    for name, data in frames.items():
        if check:
            pd.testing.assert_frame_equal(csv(DIR, name), data, check_dtype=False, rtol=1e-10, atol=1e-10)
        else:
            data.to_csv(DIR/(name+".csv"), index=False, lineterminator="\n")
    print("085 OK | 100 roles | 75 pins | 54,445 held | archived source comparisons")


if __name__ == "__main__":
    main()
