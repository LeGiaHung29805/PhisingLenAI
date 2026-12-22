"""Aggregate the five new partitions without counting replay as new evidence."""
from pathlib import Path

import pandas as pd


def summarize(folder):
    metrics = pd.read_csv(folder/"metrics.csv").query("seed!=0")
    held = pd.read_csv(folder/"folds.csv").query("part=='held' and seed!=0")
    total = metrics.query("part=='all'").set_index(["route","budget","seed"]).sort_index()
    missing = metrics.query("part=='missing'").set_index(["route","budget","seed"])
    summary = []
    for (route,b),m in total.groupby(level=["route","budget"]):
        f = held[(held.route==route)&(held.budget==b)]
        assert len(f)==25 and len(m)==5
        row = dict(route=route,budget=b,pass80_seeds=m.pass80.sum(),pass80_folds=f.pass80.sum(),
                   fail_fpr_seeds=(50*m.fp>=m.fp+m.tn).sum(),fail_fpr_folds=(50*f.fp>=f.fp+f.tn).sum(),
                   worst_fold_fpr=f.fpr.max(),missing_fp_mean=missing.loc[m.index].fp.mean())
        for col in ("recall","fpr"):
            for op in ("mean","min","max","std"):
                row[col+"_"+op] = getattr(m[col],op)()
        summary.append(row)
    cols = ["tp","fp","recall","fpr"]
    low,high = (total.xs(b,level="budget")[cols] for b in (15,20))
    return pd.DataFrame(summary),(low-high).add_prefix("delta_").reset_index()


if __name__=="__main__":
    root = Path("reports/kaggle-047")
    for name,table in zip(("summary","paired"),summarize(root)):
        table.to_csv(root/(name+".csv"),index=False)
        print(table.round(6).to_string(index=False))
