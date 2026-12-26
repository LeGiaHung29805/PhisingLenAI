"""Compare false positives and missed positives to ROOT within each route."""
from pathlib import Path

import pandas as pd


def summarize(data,folds):
    keys = ["route","arm","subset"]
    assert not data.duplicated(keys+["seed"]).any()
    assert not folds.duplicated(keys+["seed","fold"]).any()
    assert (data.groupby(keys).size()==5).all()
    assert (folds.groupby(keys).size()==25).all()
    means = data.groupby(keys).mean(numeric_only=True)
    result = []
    for route in ("W50","B1","B3"):
        sub = means.loc[route]
        root = sub.loc["ROOT"]
        for arm in sub.index.get_level_values("arm").unique():
            m = sub.loc[arm]
            h = m.loc["https_root"]
            a = m.loc["html"]
            def wins(df):
                rows = df[(df.route==route)&(df.arm==arm)&(df.subset=="https_root")]
                return int((rows.fp_fixed>rows.fp_new).sum())
            signal = h.fp<root.loc["https_root","fp"] and wins(data)>=4
            viable = signal and a.fpr<=root.loc["html","fpr"] and a.fpr<.02 and a.recall>=.8
            viable &= all(m.loc[s,"recall"]>=root.loc[s,"recall"] for s in ("html","https_root","https_path"))
            result.append(dict(route=route,arm=arm,fp=h.fp,fp_fixed=h.fp_fixed,fp_new=h.fp_new,
                               delta_fp=h.fp-root.loc["https_root","fp"],fpr=h.fpr,recall=h.recall,
                               tp_new=h.tp_new,tp_lost=h.tp_lost,delta_tp=h.tp-root.loc["https_root","tp"],
                               seeds= wins(data),folds=wins(folds),https_path_recall=m.loc["https_path","recall"],
                               http_delta_tp=sum(m.loc[s,"tp"]-root.loc[s,"tp"] for s in ("http_root","http_path")),
                               all_recall=a.recall,all_fpr=a.fpr,consistent=signal,eligible=viable))
    return pd.DataFrame(result)


if __name__=="__main__":
    root = Path("reports/kaggle-079")
    result = summarize(pd.read_csv(root/"metrics.csv"),pd.read_csv(root/"folds.csv"))
    result.to_csv(root/"summary.csv",index=False,lineterminator="\n")
