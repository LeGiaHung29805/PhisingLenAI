"""Fit the best train-CV alternative once on complete snapshots for a paired comparison."""
import argparse
import json
import subprocess
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from eval.ml.audit_baseline import replay
from eval.ml.evaluate import group_ci
from phisingml.training.train_baselines import load, digest, fit, save, candidates, THREADS, CONFIG
from phisingml.training.compare_groups import GROUPS


def main(folder):
    run=json.loads((folder/"run.json").read_bytes())
    scores=json.loads((folder/"feature-groups.json").read_bytes())
    if scores["split_hash"]!=run["split_hash"] or run["config"]!=CONFIG:
        raise ValueError("Configuration changed")
    source=Path(run["source"].replace(chr(92),"/"))
    if digest(source/"manifest.json")!=run["manifest"]:
        raise ValueError("Dataset changed")
    _,df,x=load(source)
    recall,ap,key,group=max((v["recall"],v["ap"],k,g) for k,groups in scores["results"].items()
                             for g,v in groups.items() if (k,g)!=("E02","F07"))
    name=f"{key}-{group}"
    out=folder/"challenger"
    out.mkdir(exist_ok=False)
    paired=df.coverage.eq(62).to_numpy()
    df=df[paired]
    x=x[paired]
    result,p=fit(candidates()[key],GROUPS[group],df,x,out,name)
    valid=df.split.eq("validation").to_numpy()
    pair=df[valid]
    path=out/(name+".joblib")
    if digest(path)!=result["sha256"]:
        raise ValueError("Bundle changed")
    np.testing.assert_allclose(p,replay(joblib.load(path),x[valid]),atol=1e-6,rtol=0)
    base=pd.read_parquet(folder/"validation.parquet").set_index("snapshot_id").loc[pair.snapshot_id]
    prediction=base[["E03"]].copy()
    prediction[name]=p
    prediction.to_parquet(out/"predictions.parquet")
    decisions={"E03":prediction.E03.to_numpy()>=run["validation"]["E03"]["threshold"],
               name:p>=result["threshold"]}
    ci = group_ci(pair.label.to_numpy(dtype=int),decisions,pair.group_id.to_numpy(),
                  CONFIG["bootstrap"],CONFIG["seed"])
    summary=dict(name=name,baseline_run=run["run_id"],train_recall=recall,train_ap=ap,
                 config=CONFIG,split_hash=run["split_hash"],status="RESEARCH_ONLY",
                 code_ref=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
                 validation=result,paired_ci=ci)
    save(out/"run.json",summary)
    print(ci[name])


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("folder", type=Path)
    with threadpool_limits(limits=THREADS):
        main(cli.parse_args().folder)
