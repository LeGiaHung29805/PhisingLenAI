"""Fold-level plots for the paired calibration comparison."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def plot(root):
    data = pd.read_csv(root/"metrics.csv")
    fig,axes = plt.subplots(2,4,figsize=(13,5.2),layout="constrained")
    for i,(src,title) in enumerate([("ph","PhreshPhish"),("vn","PhishVN")]):
        rows = data[(data.source==src)&(data.fold>=0)]
        for ax,key,label in zip(axes[i],["recall","fpr","brier","ece"],["Recall (%)","FPR (%)","Brier","ECE"]):
            for mode,name,color,marker in [("natural","Tự nhiên","#00678a","o"),("balanced","50/50","#ba4910","s")]:
                part = rows[rows["mode"]==mode].sort_values("fold")
                ax.plot(part.fold,part[key]*(100 if key in ("recall","fpr") else 1),
                        label=name,color=color,marker=marker)
            if key=="fpr":
                ax.axhline(2,color="gray",ls="--",lw=1)
            ax.set_title(title+" · "+label,fontsize=10)
            ax.set_xticks(range(5))
            ax.spines[["top","right"]].set_visible(False)
            ax.grid(axis="y",alpha=.25)
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc="outside lower center",ncols=2)
    fig.suptitle("042   |   So sánh hiệu chuẩn theo fold khi giữ trọng số train 50/50",fontsize=14)
    fig.savefig(root/"folds.png",dpi=135)
    plt.close(fig)


if __name__=="__main__":
    plot(Path("reports/kaggle-042"))
