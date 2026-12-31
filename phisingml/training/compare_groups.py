"""Compare F01-F07 using only grouped train folds, reusing the four baseline comparisons."""
import argparse
import json
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

from phisingml.training.train_baselines import (ALL, URL, HTML, NAMES, THREADS, load, digest,
                                              candidates, cross_validate, save)

# A domain-dependent or host-specific signal belongs to D.
D = {1,2,6,9,14,18,19,20,23,24,25,27}
# H contains static document properties. J contains script/interaction signals.
H = {28,29,44,45,46,48,49,50,51}
J = {37,43,47}
GROUPS = {"F01":sorted(set(URL)-D), "F02":URL, "F03":HTML, "F04":URL+sorted(H),
          "F05":sorted(set(ALL[:52])-J), "F06":ALL[:52], "F07":ALL}
PREVIOUS = {"F02":"B1-paired","F03":"B2","F06":"B3-no-C","F07":"E03"}


def compare(folder):
    run = json.loads((folder/"run.json").read_bytes())
    source = Path(run["source"].replace(chr(92),"/"))
    if digest(source/"manifest.json")!=run["manifest"]:
        raise ValueError("Dataset changed")
    _, df, x = load(source)
    valid = df.split.eq("train") & df.coverage.eq(62)
    x = x[valid.to_numpy()]
    y = df.loc[valid,"label"].to_numpy(dtype=int)
    folds = df.loc[valid,"fold"].to_numpy()
    models = candidates()
    out = dict(n=len(y),split_hash=run["split_hash"],
               features={k:[NAMES[i] for i in cols] for k,cols in GROUPS.items()},results={})
    for model_id in run["top3"]:
        scores = {}
        for key, cols in GROUPS.items():
            if key in PREVIOUS:
                scores[key]=run["group_cv"][model_id][PREVIOUS[key]]
            else:
                _,scores[key]=cross_validate(models[model_id],x[:,cols],y,folds)
        out["results"][model_id] = scores
        print(model_id,[(k,round(v["recall"],4)) for k,v in scores.items()],flush=True)
    out["constant_train_columns"]=[NAMES[i] for i in np.where(np.ptp(x,axis=0)==0)[0]]
    save(folder/"feature-groups.json",out)


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("folder", type=Path)
    with threadpool_limits(limits=THREADS):
        compare(cli.parse_args().folder)
