"""Render aggregate Kaggle data only. Do not pool the two evaluation populations."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import PercentFormatter


def plot(root):
    m = pd.read_csv(root/"metrics.csv")
    fit = m[m.level!="pilot"].groupby(["study","route","train"])[["recall","fpr"]].mean()
    fig,axes = plt.subplots(2,2,figsize=(12,7.5),sharey="row",layout="constrained")
    fig.suptitle("070   /   Quy mô học B1 và hiệu quả phát hiện phishing",fontsize=17,weight="bold")
    colors = {"B1":"#2459a6","W25":"#007967","W50":"#b35b08"}
    for j,(study,title) in enumerate([("scale","A   B1 trên validation 011"),("transfer","B   Pilot ngoài nhóm, giữ B3 theo fold")]):
        axes[0,j].set_title(title,pad=13,weight="bold")
        for i,col in enumerate(["recall","fpr"]):
            ax = axes[i,j]
            ax.axhline(.9 if i==0 else .02,color="#b93b59",lw=1.2,ls="--")
            for route,sub in fit.loc[study].groupby(level=0):
                ax.plot(sub.index.get_level_values("train")/1000,sub[col],marker="o",lw=2.3,
                        label=route,color=colors[route])
            ax.yaxis.set_major_formatter(PercentFormatter(1,decimals=1))
            ax.set_xticks(fit.loc[study].index.get_level_values("train").unique()/1000)
            ax.grid(axis="y",alpha=.18)
            ax.spines[["top","right"]].set_visible(False)
            if j==0:
                ax.set_ylabel("Recall" if not i else "FPR")
            if i:
                ax.set_xlabel("Số hàng học B1 (nghìn)")
            else:
                ax.legend(loc="lower right",ncol=3,frameon=False)
    fig.supxlabel("Nét đứt là mục tiêu 90% Recall và trần 2% FPR. Hai cột dùng tập đánh giá khác nhau.",fontsize=10)
    fig.savefig(root/"learning_curve.png",dpi=150)
    plt.close(fig)


if __name__=="__main__":
    plot(Path("reports/kaggle-070"))
