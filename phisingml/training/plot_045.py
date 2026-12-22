"""Plot paired pilot decisions from the aggregate 045 report."""
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd


def plot(root):
    table = pd.read_csv(root/"metrics.csv")
    pilot = table[table.part=="pilot"].set_index("route").loc[["B1","B3_first","OR","AND"]]
    fig,axes = plt.subplots(1,2,figsize=(10,4.3),layout="constrained")
    for ax,key,label,goal,hi in zip(axes,["recall","fpr"],["Recall (%)","FPR (%)"],[90,2],[101,4]):
        ax.axvline(goal,ls="--",color="#8b4b22",lw=1.4)
        for i,(_,r) in enumerate(pilot.iterrows()):
            value = r[key]*100
            color = "#146959" if (value>=goal if key=="recall" else value<goal) else "#345a82"
            ax.plot([r[key+"_lo"]*100,r[key+"_hi"]*100],[i,i],lw=2.6,color="#95abc1")
            ax.scatter([value],[i],s=76,color=color,zorder=4)
            ax.text(value,i-.18,f"{value:.2f}%",ha="center",color=color,fontsize=10)
        ax.set_yticks(range(4),["B1","Ưu tiên B3","OR","AND"])
        ax.set_ylim(3.5,-.7)
        ax.set_xlim(57 if key=="recall" else -.1,hi)
        ax.set_title(label,loc="left")
        ax.grid(axis="x",alpha=.15)
        ax.spines[["top","right","left"]].set_visible(False)
    fig.suptitle("045   |   B1 và B3 trên 1.554 mẫu pilot PhreshPhish",fontsize=15)
    fig.supxlabel("Đoạn ngang là khoảng 95% theo nhóm. Nét đứt đánh dấu Recall 90% và FPR 2%.",fontsize=10)
    fig.savefig(root/"comparison.png",dpi=150)
    plt.close(fig)


if __name__=="__main__":
    plot(Path("reports/kaggle-045"))
