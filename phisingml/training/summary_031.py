"""Aggregate primary out-of-fold counts, retaining paired FULL changes."""
from pathlib import Path
import pandas as pd

ROOT = Path("reports/kaggle-031")


def summarize(root):
    data = pd.read_csv(root/"slices.csv",dtype={"model":str})
    by = data.groupby(["variant","model","group"])
    assert by.fold.nunique().eq(5).all() and by.size().eq(5).all()
    sums = by[["positive","negative","tp","fp","rescued","lost","added_fp","removed_fp"]].sum()
    sums["delta_tp"] = sums.rescued-sums.lost
    sums["delta_fp"] = sums.added_fp-sums.removed_fp
    sums["recall"] = sums.tp/sums.positive
    sums["fpr"] = sums.fp/sums.negative
    sums.to_csv(root/"summary.csv")
    history = []
    for variant in data.variant.unique():
        h = pd.read_csv(root/(variant+"_history.csv"),dtype={"model":str})
        history.append(h.query("part=='held' and limit=='primary'").assign(variant=variant))
    df = pd.concat(history)
    df["total_loss"] = df.loss*df.n
    totals = df.groupby(["variant","model"])[["n","tp","fp","tn","fn","total_loss"]].sum()
    totals["loss"] = totals.total_loss/totals.n
    totals["recall"] = totals.tp/(totals.tp+totals.fn)
    totals["fpr"] = totals.fp/(totals.fp+totals.tn)
    totals.to_csv(root/"pooled.csv")


if __name__=="__main__":
    summarize(ROOT)
