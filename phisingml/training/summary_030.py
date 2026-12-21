"""Summarize out-of-fold paired counts and direction across folds."""
from pathlib import Path
import pandas as pd

ROOT = Path("reports/kaggle-030")


def aggregate(source,keys,columns):
    table = pd.read_csv(ROOT/(source+".csv"),dtype={"model":str})
    groups = table.groupby(keys)
    assert groups.size().eq(5).all() and groups.fold.nunique().eq(5).all()
    out = groups[columns].sum()
    out["delta_tp"] = out.rescued-out.lost
    out["delta_fp"] = out.added_fp-out.removed_fp
    if source=="sensitivity":
        out["delta_loss"] = out.loss_sum/out.n
        out["folds_loss_up"] = groups.loss_sum.apply(lambda v:(v>0).sum())
    if source=="slices":
        out["recall"] = out.tp/out.positive
        out["fpr"] = out.fp/out.negative
    out.to_csv(ROOT/(source+"-summary.csv"))
    return out


if __name__=="__main__":
    cols = ["rescued","lost","added_fp","removed_fp"]
    aggregate("sensitivity",["model","group","feature"],cols+["n","loss_sum"])
    aggregate("pairs",["variant","model","group","intervention"],cols+["joint_flips"])
    aggregate("slices",["variant","model","group"],cols+["positive","negative","joint","joint_saved","tp","fp"])
