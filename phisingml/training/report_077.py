"""Summarize paired OOF decisions without ranking on a confirmation set."""
from pathlib import Path

import pandas as pd

from .root_077 import ARMS


def summarize(data):
    assert not data.duplicated(["arm","route","seed","subset"]).any()
    assert (data.groupby(["arm","route","subset"]).size()==5).all()
    means = data.drop(columns="seed").groupby(["route","subset","arm"]).mean()
    rows = []
    for route in ("B1","W50"):
        by = means.loc[route]
        base = by.loc["html","BASE"]
        for arm in ARMS:
            html = by.loc["html",arm]
            root = by.loc["root",arm]
            path = by.loc["https_path",arm]
            root_delta = root.fpr-by.loc["root","BASE"].fpr
            path_delta = path.recall-by.loc["https_path","BASE"].recall
            paired = data[(data.route==route)&(data.subset=="html")].pivot(index="seed",columns="arm",values="fp")
            rows.append(dict(route=route,arm=arm,**html.to_dict(),root_fpr=root.fpr,
                https_path_recall=path.recall,delta_root_fpr=root_delta,delta_path_recall=path_delta,
                seeds_fewer_fp=int((paired[arm]<paired.BASE).sum()),
                improves=bool(root_delta<0 and path_delta>=0 and html.fpr<.02 and
                              html.fpr<=base.fpr and html.recall>=max(.80,base.recall))))
    return pd.DataFrame(rows)


if __name__=="__main__":
    root = Path("reports/kaggle-077")
    result = summarize(pd.read_csv(root/"metrics.csv"))
    result.to_csv(root/"summary.csv",index=False,lineterminator="\n")
