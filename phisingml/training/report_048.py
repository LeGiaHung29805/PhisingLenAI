"""Join 048 aggregate diagnostics and compare the two perturbations by fold."""
from pathlib import Path

import pandas as pd


def compare(folder):
    key = ["seed","fold","route"]
    base = pd.read_csv(folder/"concentration.csv").set_index(key)
    base["fpr"] = base.fp/base.neg
    base["violation"] = 50*base.fp>=base.neg
    sims = pd.read_csv(folder/"sensitivity.csv")
    for mode in ("threshold","groups"):
        block = sims[sims["mode"]==mode].set_index(key)
        base[mode+"_sd"] = block.fpr_sd
        base[mode+"_risk"] = block.over/block.reps
    assert len(base)==50 and not base.isna().any().any()
    base["threshold_larger"] = base.threshold_sd>base.groups_sd
    return base.reset_index()


if __name__=="__main__":
    root = Path("reports/kaggle-048")
    df = compare(root)
    df.to_csv(root/"comparison.csv",index=False)
    for part in (df,df[df.violation]):
        print(part.groupby("route").agg(folds=("seed","size"),threshold_larger=("threshold_larger","sum"),
              sd_threshold=("threshold_sd","median"),sd_groups=("groups_sd","median"),
              max_fp=("max_fp","max"),still_over=("still_over","sum")).round(6).to_string())
    print(df[df.violation].round(5).to_string(index=False))
