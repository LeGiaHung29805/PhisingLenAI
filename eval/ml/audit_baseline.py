"""Validate local research bundles, paired scores and B1 fallback without touching test."""
import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from eval.ml.evaluate import group_ci, metrics
from phisinglenai.features.extractor import snapshot_features
from phisingml.datasets.import_sources import digest, RAW
from phisingml.training.train_baselines import load, score, save


def replay(bundle, x):
    model = bundle["model"]
    raw = score(model,np.ascontiguousarray(x[:,bundle["columns"]]))
    if not hasattr(model,"decision_function"):
        p = np.clip(raw.astype(float),1e-7,1-1e-7)
        raw = np.log(p/(1-p))
    return bundle["calibration"].predict_proba(raw[:,None])[:,1]


def audit(folder):
    report = json.loads((folder/"run.json").read_bytes())
    source = Path(report["source"].replace(chr(92),"/"))
    if digest(source/"manifest.json") != report["manifest"]:
        raise ValueError("Source manifest changed")
    meta, df, x = load(source)
    mask = df.split.eq("validation").to_numpy()
    val = df[mask].reset_index(drop=True)
    x = x[mask]
    saved = pd.read_parquet(folder/"validation.parquet").reset_index(drop=True)
    if not saved.snapshot_id.equals(val.snapshot_id):
        raise ValueError("Validation row mismatch")
    paired = val.coverage.eq(62).to_numpy()
    answers = {}
    for key, row in report["validation"].items():
        path = folder/(key+".joblib")
        if digest(path)!=row["sha256"]:
            raise ValueError("Corrupt bundle")
        bundle = joblib.load(path)  # Only locally trained, trusted bundles.
        use = np.ones(len(val),dtype=bool) if key in ("E01","E02") else paired
        p = replay(bundle, x[use])
        np.testing.assert_allclose(saved.loc[use,key],p,atol=1e-6,rtol=0)
        if bundle["threshold"] is None:
            raise ValueError("No feasible threshold")
        answers[key] = p>=bundle["threshold"]
        np.testing.assert_array_equal(saved.loc[use,key].to_numpy()>=bundle["threshold"],answers[key])
    p = saved["E03"].fillna(saved["E02"]).to_numpy()
    t = np.where(paired,report["validation"]["E03"]["threshold"],report["validation"]["E02"]["threshold"])
    y = val.label.to_numpy(dtype=int)
    decisions = p>=t
    def summary(keep):
        if not keep.any():
            return {"n":0}
        probs, truth, predicted = p[keep], y[keep], decisions[keep]
        # Classification metrics use the two preselected branch thresholds.
        result = metrics(truth,predicted.astype(float),0.5)
        del result["threshold"]
        confidence = metrics(truth,probs,.5)
        for field in ["pr_auc","roc_auc","brier","ece"]:
            result[field]=confidence[field]
        return result
    output = {"models_reloaded":len(answers),"routed":summary(np.ones(len(y),dtype=bool)),
              "fallback":summary(~paired),
              "languages":{k:summary(val.lang.eq(k).to_numpy()) for k in ("en","vi","ja")},
              "delta_c":group_ci(y[paired],{k:answers[k] for k in ("B3-no-C","E03")},
                                 val.group_id.to_numpy()[paired],2000,42)["E03"]}
    output["years"]={yr:summary(val.date.str.startswith(yr).to_numpy()) for yr in ("2024","2025")}
    # Replay one real example per confusion-matrix cell and all fallback examples.
    indices = set(np.flatnonzero(~paired))
    for truth in [0,1]:
        for decision in [0,1]:
            hits = np.flatnonzero(paired & (y==truth) & (decisions==decision))
            indices.update(hits[:1])
    selected = val.loc[sorted(indices)]
    count = 0
    for name, rows in selected.groupby("shard"):
        raw = RAW/name
        if digest(raw)!=meta["hashes"][name]:
            raise ValueError("Raw snapshot changed")
        needed = dict(zip(rows.row_num,rows.index))
        offset=0
        for batch in pq.ParquetFile(raw).iter_batches(32,columns=["url","html","sha256"]):
            for pos in list(needed):
                if offset<=pos<offset+len(batch):
                    i=needed.pop(pos)
                    example=batch.slice(pos-offset,1).to_pylist()[0]
                    if example["sha256"]!=val.snapshot_id.iat[i]:
                        raise ValueError("Wrong snapshot")
                    features, reason=snapshot_features(example["url"],example["html"])
                    if (reason is None)!=bool(paired[i]):
                        raise ValueError("Fallback mismatch")
                    np.testing.assert_allclose(list(features.values()),x[i,:len(features)],rtol=1e-6)
                    count+=1
            offset+=len(batch)
            if not needed:
                break
    if count != len(indices):
        raise ValueError("Incomplete replay")
    output["raw_parity_checks"]=count
    save(folder/"audit.json",output)
    print(json.dumps(output,indent=2))


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("folder", type=Path)
    audit(cli.parse_args().folder)
