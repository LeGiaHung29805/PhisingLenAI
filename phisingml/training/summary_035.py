"""Pool disjoint held counts. Report only ranges for overlapping fit data."""
from pathlib import Path

import numpy as np
import pandas as pd

from phisingml.training.summary_031 import summarize

COUNTS = ["held_pos","held_neg","tp","fp","tn","fn"]
FIXED = ["grid","lex022","host026","path026"]


def rates(total):
    total["recall"] = total.tp/total.held_pos.replace(0,np.nan)
    total["fpr"] = total.fp/total.held_neg.replace(0,np.nan)
    return total


def aggregate(root):
    summarize(root)
    df = pd.read_csv(root/"coverage.csv")
    fixed = df[df.feature.isin(FIXED)]
    group = fixed.groupby(["feature","cell"])
    assert group.fold.nunique().eq(5).all() and group.size().eq(5).all()
    total = rates(group[COUNTS].sum())
    for key in ("groups_neg","groups_pos","fit_neg","fit_pos"):
        total[key+"_min"] = group[key].min()
        total[key+"_max"] = group[key].max()
    total.to_csv(root/"fixed.csv")

    grid = df.query("feature=='grid'").copy()
    grid["minimum"] = grid[["groups_neg","groups_pos"]].min(axis=1)
    rows = []
    for field in ("minimum","groups_neg","groups_pos"):
        bands = pd.cut(grid[field],[-1,0,9,49,np.inf],labels=["zero","1-9","10-49","50+"])
        counts = grid.groupby(bands,observed=False)
        table = rates(counts[COUNTS].sum())
        table["fold_cells"] = counts.size()
        rows.append(table.rename_axis("band").reset_index().assign(support=field))
    pd.concat(rows).to_csv(root/"support.csv",index=False)

    numeric = df[~df.feature.isin(FIXED)]
    # Use fit-relative support, never pool quantile bins across different edges.
    rows = []
    for name,part in numeric.groupby("feature"):
        for label,error in (("neg","fp"),("pos","fn")):
            for limit in (1,10,50):
                low = part[part["groups_"+label]<limit]
                rows.append(dict(feature=name,label=label,below=limit,
                                 held=low["held_"+label].sum(),errors=low[error].sum()))
    pd.DataFrame(rows).to_csv(root/"numeric_support.csv",index=False)


if __name__=="__main__":
    aggregate(Path("reports/kaggle-035"))
