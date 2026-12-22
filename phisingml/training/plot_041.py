"""Plot paired 041 folds from aggregate outputs."""
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd


def plot(root):
    x = pd.read_csv(root/"metrics.csv")
    x = x[(x.view=="all")&(x.fold>=0)]
    fig,axes = plt.subplots(2,3,figsize=(11,5.8),layout="constrained")
    for i,(s,name) in enumerate([("ph","PhreshPhish"),("vn","PhishVN")]):
        for j,(key,title) in enumerate([("recall","Recall"),("fpr","FPR"),("pr_auc","AP")]):
            ax = axes[i,j]
            pairs = x[x.source==s].pivot(index="fold",columns="mode",values=key)*100
            for k,(mode,label,color) in enumerate([("natural","Tự nhiên","#165d83"),("balanced","50/50","#b94914")]):
                ax.plot(pairs.index+1,pairs[mode],color=color,marker="os"[k],label=label)
            if key=="fpr":
                ax.axhline(2,color="#606060",ls="--",lw=1)
                ax.set_ylim(bottom=0)
            if key=="recall":
                ax.axhline(80,color="#606060",ls="--",lw=1)
            ax.set_title(f"{name} · {title} (%)",fontsize=11)
            ax.set_xticks(range(1,6))
            ax.grid(axis="y",alpha=.2)
            ax.spines[["top","right"]].set_visible(False)
    axes[0,0].legend(ncols=2,fontsize=9,loc="upper center")
    fig.suptitle("041   |   Ảnh hưởng của trọng số nguồn trên từng fold",fontsize=15)
    fig.supxlabel("Fold 1–5 tương ứng 0–4 trong CSV. Nét đứt đánh dấu Recall 80% và FPR 2%.",fontsize=10)
    fig.savefig(root/"folds.png",dpi=150)
    plt.close(fig)


if __name__=="__main__":
    plot(Path("reports/kaggle-041"))
