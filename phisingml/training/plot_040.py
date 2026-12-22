"""Render 040 from aggregate Kaggle output only."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def plot(root):
    data = pd.read_csv(root/"metrics.csv")
    fig,axes = plt.subplots(2,2,figsize=(10,5.4),layout="constrained")
    names = {"ph":"PhreshPhish","vn":"PhishVN","both":"Kết hợp"}
    for i,src in enumerate(("ph","vn")):
        for j,(metric,title,target) in enumerate([("recall","Recall",80),("fpr","FPR",2)]):
            ax = axes[i,j]
            ax.axvline(target,ls="--",color="#ae481a",lw=1.3)
            for k,mode in enumerate(names):
                d = data[(data.source==src)&(data["mode"]==mode)&(data.view=="all")]
                x = d[d.fold>=0][metric]*100
                value = d[d.fold==-1][metric].item()*100
                ax.plot([x.min(),x.max()],[k,k],color="#99bbcc",lw=2)
                ax.scatter(x,[k]*5,s=20,color="#6598ad")
                ax.scatter(value,k,s=70,marker="D",color="#003953")
                ax.text(1.02,k,f"{value:.3f}%",transform=ax.get_yaxis_transform(),va="center")
            ax.set_yticks(range(3),names.values())
            ax.set_ylim(2.5,-.5)
            ax.set_xlim(left=0)
            ax.set_title(f"Đánh giá trên {names[src]} · {title} (%)",loc="left",fontsize=11)
            ax.spines[["top","right","left"]].set_visible(False)
            ax.grid(axis="x",alpha=.15)
    fig.suptitle("040   |   Nguồn huấn luyện và kết quả ngoài fold",fontsize=15)
    fig.supxlabel("Chấm tròn = từng fold     ◆ = gộp số đếm     Nét đứt = Recall 80% hoặc FPR 2%",fontsize=10)
    fig.savefig(root/"comparison.png",dpi=160)
    plt.close(fig)


if __name__=="__main__":
    plot(Path("reports/kaggle-040"))
