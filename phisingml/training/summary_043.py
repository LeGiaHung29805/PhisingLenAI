"""Summarize aggregate 043 outputs, weighting fold contrasts by matched misses."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from phisingml.training.summary_031 import summarize


def report(root):
    summarize(root)
    a = pd.read_csv(root/"attribution.csv",dtype={"model":str})
    for col in ("fn_mean","tp_mean","delta"):
        a[col+"_sum"] = a[col]*a.matched
    a["negative_folds"] = (a.delta<0).astype(int)
    totals = a.groupby(["model","feature"])[["matched","negative_folds","fn_mean_sum","tp_mean_sum","delta_sum"]].sum()
    for col in ("fn_mean","tp_mean","delta"):
        totals[col] = totals.pop(col+"_sum")/totals.matched
    totals.to_csv(root/"matched.csv")
    tab = pd.read_csv(root/"strata.csv")
    tab["root"] = tab.path.eq(0)
    tab = tab.groupby(["https","root","label"])[["n","common","both_tp","positive022","positive_avg"]].sum()
    tab["common_rate"] = tab.common/tab.n
    tab["avg_positive_rate"] = tab.positive_avg/tab.n
    tab.to_csv(root/"protocol.csv")
    fig,axes = plt.subplots(1,2,figsize=(10,4.3),layout="constrained")
    for ax,model,names in zip(axes,["022","026"],[["grams_total","numeric_total"],["host_grams","path_grams","numeric_total"]]):
        sub = a[(a.model==model)&a.feature.isin(names)]
        labels = dict(grams_total="N-gram URL",host_grams="N-gram hostname",
                      path_grams="N-gram path",numeric_total="28 biến số")
        for i,name in enumerate(names):
            m = totals.loc[(model,name),"delta"]
            values = sub.loc[sub.feature==name,"delta"]
            ax.barh(i,m,height=.45,color="#afd3e5")
            ax.scatter(values,np.full(len(values),i),color="#17415b",s=24)
            ax.text(.98,i,f"{m:+.3f}",ha="right",va="center",transform=ax.get_yaxis_transform())
        ax.set_yticks(range(len(names)),[labels[n] for n in names])
        ax.invert_yaxis()
        ax.axvline(0,color="gray",lw=.8)
        ax.set_title("LinearSVC "+model)
        ax.spines[["top","left","right"]].set_visible(False)
    low,high = min(ax.get_xlim()[0] for ax in axes),max(ax.get_xlim()[1] for ax in axes)
    for ax in axes:
        ax.set_xlim(low,high+.22*(high-low))
    fig.suptitle("043   |   Chênh lệch điểm giữa phishing bỏ sót và phát hiện đúng")
    fig.supxlabel("Cột là trung bình theo số ca bỏ sót có đối chứng. Mỗi chấm là một fold.",fontsize=10)
    fig.savefig(root/"margin.png",dpi=145)
    plt.close(fig)


if __name__=="__main__":
    report(Path("reports/kaggle-043"))
