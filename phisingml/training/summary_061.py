"""Reconstruct 061 aggregate tables and orient both contrasts toward inclusion."""
from pathlib import Path

import pandas as pd

from .summary_060 import summarize


def contrast(root):
    rows = pd.read_csv(root/"states.csv")
    rows["tp"] = rows.rescued-rows.lost
    rows["fp"] = rows.added-rows.fixed
    data = []
    for name,group in rows.groupby("trial",sort=False):
        if name in ("base","Navigation"):
            continue
        mode,feature = name.split("_",1)
        all_rows = group[group.state=="all"]
        usable = group[group.state=="usable"]
        data.append(dict(feature=feature,mode=mode,tp=all_rows.tp.mean(),fp=all_rows.fp.mean(),
                         wins=(all_rows.tp>0).sum(),usable_tp=usable.tp.mean(),usable_fp=usable.fp.mean(),
                         groups_up=all_rows.tp_up.mean(),groups_down=all_rows.tp_down.mean(),
                         max_group_tp=all_rows.tp_max_abs.max()))
    out = pd.DataFrame(data)
    out["consistent"] = ((out.wins>=4)&(out.fp<=0)).groupby(out.feature).transform("all")
    return out


if __name__=="__main__":
    root = Path("reports/kaggle-061")
    summarize(root).to_csv(root/"summary.csv",float_format="%.10f",lineterminator="\n")
    contrast(root).to_csv(root/"contrasts.csv",index=False,lineterminator="\n")
