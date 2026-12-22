"""Rebuild the paired 060 summary from aggregate Kaggle tables."""
from pathlib import Path

import pandas as pd


def summarize(root):
    keys = ["route","trial"]
    metrics = pd.read_csv(root/"metrics.csv")
    folds = pd.read_csv(root/"folds.csv")
    slices = pd.read_csv(root/"slices.csv")
    misses = pd.read_csv(root/"misses.csv").query("cell==-1")
    repeated = pd.read_csv(root/"repeated.csv").query("cell==-1")
    by = metrics.groupby(keys,sort=False)
    tab = by[["recall","fpr","precision","macro_f1","ap","auc","brier","ece"]].mean()
    tab["min_recall"] = by.recall.min()
    tab["max_fpr"] = by.fpr.max()
    for part,limit in (("tune",15),("held",20)):
        f = folds[folds.part==part].copy()
        f["over"] = 1000*f.fp >= limit*(f.fp+f.tn)
        tab[part+"_over"] = f.groupby(keys).over.sum()
    tab["http_root_fp"] = slices.query("https==0 and root==1").groupby(keys).fp.sum()
    tab["https_path_fn"] = slices.query("https==1 and root==0").groupby(keys).fn.sum()
    for col in ("rescued","lost","fixed","added"):
        tab[col] = slices.groupby(keys)[col].sum()/5
    for cohort,rows in misses.groupby("cohort"):
        tab[cohort] = rows.groupby(keys).detected.mean()
    for n,rows in repeated.groupby("minimum"):
        tab[f"at_least_{n}"] = rows.set_index(keys).detected
    tab["advance"] = False
    ref = tab.loc[("W25","base"),:]
    for trial,row in tab.loc["W25"].iterrows():
        eligible = metrics.query("route=='W25' and trial==@trial")
        ok = (5*eligible.tp >= 4*(eligible.tp+eligible.fn)) & (50*eligible.fp < eligible.fp+eligible.tn)
        tab.loc[("W25",trial),"advance"] = (
            ok.all() and row.recall>ref.recall and row.tune_over==0
            and row.held_over<=ref.held_over and row.http_root_fp<=ref.http_root_fp
            and row.https_path_fn<=ref.https_path_fn
        )
    return tab


if __name__=="__main__":
    root = Path("reports/kaggle-060")
    summarize(root).to_csv(root/"summary.csv",float_format="%.10f",lineterminator="\n")
