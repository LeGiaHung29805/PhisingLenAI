"""Summarize repeated splits without treating them as independent observations."""
from pathlib import Path

import pandas as pd


def summarize(folder):
    f = pd.read_csv(folder/"folds.csv")
    m = pd.read_csv(folder/"metrics.csv")
    s = pd.read_csv(folder/"slices.csv")
    keys = ["route","trial"]
    summary = m.groupby(keys).agg(recall=("recall","mean"),fpr=("fpr","mean"),
                                  passed=("pass80","sum"),tp=("tp","sum"),fp=("fp","sum"))
    for part,b in (("tune",15),("held",20)):
        v = f[f.part==part]
        summary[part+"_violations"] = (1000*v.fp>=b*(v.fp+v.tn)).groupby([v.route,v.trial]).sum()
    groups = s.groupby(keys+["https","root"])[["tp","fp","tn","fn"]].sum()
    groups["recall"] = groups.tp/(groups.tp+groups.fn)
    groups["fpr"] = groups.fp/(groups.fp+groups.tn)
    return summary,groups


if __name__=="__main__":
    folder = Path("reports/kaggle-058")
    summary,groups = summarize(folder)
    summary.to_csv(folder/"summary.csv")
    groups.to_csv(folder/"by_structure.csv")
    print(summary.round(6).to_string())
    print(groups.loc["W25"].round(5).to_string())
    data = pd.read_csv(folder/"matched.csv").query("route=='W25'")
    print(data.groupby(["axis","label","trial"])[["covered0","n0","covered1","n1","mass","rate0","rate1","gap"]].mean().round(5).to_string())
