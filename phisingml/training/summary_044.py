"""Aggregate 044 diagnostic outputs without transferring per-row scores."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def summarize(root):
    impact = pd.read_csv(root/"impact.csv",dtype={"model":str})
    cols = ["tp","fp","tn","fn","rescued","lost","added_fp","removed_fp"]
    p = impact.groupby(["model","subset","variant"])[cols].sum()
    p["recall"] = p.tp/(p.tp+p.fn)
    p["fpr"] = p.fp/(p.fp+p.tn)
    p["changed"] = p[cols[4:]].sum(axis=1)
    p.to_csv(root/"pooled.csv")
    a = pd.read_csv(root/"support.csv")
    s = a.groupby(["part","band","label"])[["signed","absolute","n","rows","grams"]].sum()
    s["contribution"] = s.signed/s.n
    s["mean_abs_mass"] = s.absolute/s.n
    s["coverage"] = s.rows/s.n
    s.to_csv(root/"support_summary.csv")
    c = pd.read_csv(root/"contrast.csv")
    for col in ("fn_mean","tp_mean","delta"):
        c[col] *= c.matched
    means = c.groupby("feature")[["fn_mean","tp_mean","delta","matched"]].sum()
    for col in ("fn_mean","tp_mean","delta"):
        means[col] /= means.matched
    means.to_csv(root/"matched.csv")
    order = ["one","two_five","six_49","common50"]
    fig,axes = plt.subplots(1,2,figsize=(10,4.1),layout="constrained",sharey=True)
    for label,ax in enumerate(axes):
        for j,(part,name,color) in enumerate([("fit","Fit","#12658a"),("held","Ngoài fold","#bd5120")]):
            values = [s.loc[(part,b,label),"contribution"] for b in order]
            bars = ax.bar(np.arange(4)+(j-.5)*.4,values,.4,color=color,label=name)
            ax.bar_label(bars,fmt="%.3f",fontsize=8,padding=3)
        ax.set_xticks(range(4),["1","2–5","6–49","≥50"])
        ax.axhline(0,color="#556168",lw=.8)
        ax.set_title(["Hợp pháp","Phishing"][label])
        ax.margins(y=.2)
        ax.spines[["top","right"]].set_visible(False)
    axes[0].set_ylabel("Đóng góp trung bình vào điểm SVM 026")
    axes[0].legend()
    fig.suptitle("044   |   N-gram hostname theo số nhóm fit chứa cùng ô băm")
    fig.savefig(root/"support.png",dpi=155)
    plt.close(fig)


if __name__=="__main__":
    summarize(Path("reports/kaggle-044"))
