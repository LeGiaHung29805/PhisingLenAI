"""Summarize pilot-only comparisons without reselecting thresholds."""
from pathlib import Path

import pandas as pd

from .summary_060 import summarize


def compare(root):
    states = pd.read_csv(root/"states.csv")
    rows = []
    for state,group in states.groupby("state"):
        data = group.set_index(["trial","seed"]).sort_index()
        for ref in ("base","raw_split"):
            base = data.loc[ref]
            for name in group.trial.unique():
                if ref!="base" and name!="bin_split":
                    continue
                x = data.loc[name]
                tp,fp = x.tp-base.tp,x.fp-base.fp
                rows.append(dict(state=state,trial=name,reference=ref,
                                 positives=(x.tp+x.fn).mean(),negatives=(x.fp+x.tn).mean(),
                                 tp_delta=tp.mean(),fp_delta=fp.mean(),wins=(tp>0).sum(),
                                 losses=(tp<0).sum(),stable=(tp>0).sum()>=4 and fp.sum()<=0))
    return pd.DataFrame(rows)


if __name__=="__main__":
    root = Path("reports/kaggle-062")
    summarize(root).to_csv(root/"summary.csv",float_format="%.10f",lineterminator="\n")
    compare(root).to_csv(root/"comparisons.csv",index=False,lineterminator="\n")
