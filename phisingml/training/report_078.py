"""Registered comparison on held pilot pages, never on confirmation data."""
from pathlib import Path

import pandas as pd


def summarize(data):
    keys = ["route","subset","arm"]
    assert not data.duplicated([*keys,"seed"]).any()
    assert (data.groupby(keys).size()==5).all()
    means = data.groupby(keys).mean(numeric_only=True).drop(columns="seed")
    result = []
    for route in ("B1","W50"):
        by = means.loc[route]
        html = by.loc["html"]
        base = html.loc["ROOT"]
        part = data[(data.route==route)&(data.subset=="html")]
        paired = part.pivot(index="seed",columns="arm",values="fp")
        for arm in ("ROOT","P05","P15"):
            s = html.loc[arm]
            root = by.loc["https_root",arm].fpr
            path = by.loc["https_path",arm].recall
            improves = (s.flip_rate<base.flip_rate and s.mean_abs_shift<base.mean_abs_shift
                        and s.recall>=max(base.recall,.8) and s.fpr<=base.fpr and s.fpr<.02
                        and root<=by.loc["https_root","ROOT"].fpr and path>=by.loc["https_path","ROOT"].recall)
            result.append(dict(route=route,arm=arm,**s.to_dict(),https_root_fpr=root,
                               https_path_recall=path,seeds_fewer_fp=int((paired[arm]<paired.ROOT).sum()),
                               improves=bool(improves)))
    return pd.DataFrame(result)


if __name__=="__main__":
    root = Path("reports/kaggle-078")
    summarize(pd.read_csv(root/"metrics.csv")).to_csv(root/"summary.csv",index=False,lineterminator="\n")
