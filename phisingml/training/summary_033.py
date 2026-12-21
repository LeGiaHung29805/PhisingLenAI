"""Aggregate disjoint held groups. Fit partitions overlap, so report ranges."""
from pathlib import Path

import pandas as pd

from phisingml.training.summary_031 import summarize


def aggregate(root):
    summarize(root)
    d = pd.read_csv(root/"diagnostics.csv")
    g = d.groupby(["target","part","label"])
    assert g.fold.nunique().eq(5).all() and g.size().eq(5).all()
    result = g.sum().drop(columns=["fold","fit","fit_groups"])
    result["max_errors"] = g.max_errors.max()
    result["error_rate"] = result.errors/result.n
    result["fit_min"] = g.fit.min()
    result["fit_max"] = g.fit.max()
    result.to_csv(root/"diagnostic_summary.csv")


if __name__=="__main__":
    aggregate(Path("reports/kaggle-033"))
