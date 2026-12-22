"""Descriptive comparisons on repeated pilot predictions."""
from pathlib import Path

import pandas as pd


def summarize(root):
    folds = pd.read_csv(root/"folds.csv").query("part=='held'")
    metrics = pd.read_csv(root/"metrics.csv").query("part=='all'")
    recurrence = pd.read_csv(root/"recurrence.csv").query("appearances==5")
    keys = ["route","method"]
    result = []
    for (route,method),f in folds.groupby(keys):
        m = metrics[(metrics.route==route)&(metrics.method==method)]
        r = recurrence[(recurrence.route==route)&(recurrence.method==method)].iloc[0]
        assert len(m)==5 and len(f)==25
        result.append(dict(route=route,method=method,recall=m.recall.mean(),fpr=m.fpr.mean(),
                           pass_seeds=m.pass80.sum(),pass_folds=f.pass80.sum(),adjusted=f.adjusted.sum(),
                           violations=(50*f.fp>=f.fp+f.tn).sum(),worst=f.fpr.max(),sd=f.fpr.std(),
                           persistent=r.groups,retained=r.also_persistent_original,fp=f.fp.sum(),tp=f.tp.sum()))
    return pd.DataFrame(result)


if __name__=="__main__":
    root = Path("reports/kaggle-049")
    summary = summarize(root)
    summary.to_csv(root/"summary.csv",index=False)
    print(summary.round(7).to_string(index=False))
