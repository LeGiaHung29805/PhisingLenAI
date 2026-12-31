"""Offline train-only grouped CV, calibration and validation for PhisingLenAI."""
import argparse
import json
import platform
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import tldextract
from sklearn.base import clone
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC
from sklearn.tree import DecisionTreeClassifier
from threadpoolctl import threadpool_limits
from xgboost import XGBClassifier, DMatrix

from eval.ml.evaluate import group_ci, metrics, threshold
from phisinglenai.features.schema import NAMES
from phisingml.datasets.extract import CACHE
from phisingml.datasets.import_sources import digest, REV, REPO, shards
from phisingml.datasets.split_groups import check, FEATURES

CONFIG = json.loads(Path("phisingml/experiments/baselines.json").read_bytes())
SEED = CONFIG["seed"]
CAP = CONFIG["fpr_cap"]
THREADS = CONFIG["threads"]
ALL = list(range(62))
URL = ALL[:28]
HTML = ALL[28:52]
PAIR = {"B1-paired": URL, "B2": HTML, "B3-no-C": ALL[:52], "E03": ALL}


def load(source):
    meta = json.loads((source/"manifest.json").read_bytes())
    if (meta["revision"] != REV or meta["source"] != REPO or
            meta["license_status"] != "APPROVED" or meta["seed"] != SEED or
            meta["label_map"] != {"benign": 0, "phish": 1} or
            meta["extractor"] != digest(FEATURES/"web.py") or
            meta["schema"] != digest(FEATURES/"schema.json") or
            meta["psl"] != digest(Path(tldextract.__file__).parent/".tld_set_snapshot")):
        raise ValueError("Unapproved source, label map or schema")
    for name in ("samples.parquet","labels.parquet","splits.csv","author_keys.parquet"):
        if digest(source/name) != meta["checksums"][name]:
            raise ValueError("Corrupt data " + name)
    df = pd.read_parquet(source/"samples.parquet")
    author = pd.read_parquet(source/"author_keys.parquet")
    if (len(author)!=168060 or not author.split.eq("AUTHOR_TEST").all() or
        not df.split.isin(["train","validation","calibration","test"]).all() or
        not df.shard.isin([n for n in shards(True) if n.startswith("train-")]).all() or
        not df.synthetic.eq(False).all() or not df.coverage.isin([28,62]).all()):
        raise ValueError("Unexpected sample")
    check(pd.concat([df, author],ignore_index=True))
    check(df[df.split=="train"],"fold")
    # Never load internal test labels into the training frame.
    dev = df[df.split!="test"].copy()
    labels = pd.read_parquet(source/"labels.parquet",filters=[("snapshot_id","in", dev.snapshot_id.tolist())])
    dev = dev.merge(labels, on="snapshot_id", how="left", validate="one_to_one")
    if not dev.label.isin([0,1]).all():
        raise ValueError("Unknown label")
    X = np.full((len(dev),62), np.nan,dtype=np.float32)
    for i, row in enumerate(dev.features):
        if len(row) != dev.coverage.iat[i] or not np.isfinite(row).all():
            raise ValueError("Feature schema mismatch")
        X[i,:len(row)] = row
    return meta, dev, X


def candidates():
    from lightgbm import LGBMClassifier
    from catboost import CatBoostClassifier
    opts = dict(n_estimators=CONFIG["trees"], random_state=SEED,n_jobs=THREADS)
    boost = dict(**opts,learning_rate=CONFIG["learning_rate"],max_depth=CONFIG["max_depth"])
    return {
        "E01": make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, random_state=SEED)),
        "E02": XGBClassifier(**boost,tree_method="hist",eval_metric="logloss"),
        "S01": DecisionTreeClassifier(max_depth=12, min_samples_leaf=5, random_state=SEED),
        "S02": RandomForestClassifier(**opts,min_samples_leaf=2),
        "S03": ExtraTreesClassifier(**opts,min_samples_leaf=2),
        "S04": LGBMClassifier(**boost,verbosity=-1,force_col_wise=True),
        "S05": CatBoostClassifier(iterations=CONFIG["trees"],depth=CONFIG["max_depth"],
                 learning_rate=CONFIG["learning_rate"], random_seed=SEED, verbose=False,
                 thread_count=THREADS,allow_writing_files=False),
        "S06": make_pipeline(StandardScaler(), LinearSVC(dual=False,max_iter=5000,random_state=SEED)),
    }


def score(model, X):
    if hasattr(model,"decision_function"):
        return model.decision_function(X)
    if model.__class__.__name__ == "LGBMClassifier":
        return model.booster_.predict(X,num_threads=THREADS)
    return model.predict_proba(X)[:,1]


def cross_validate(model, X, y, folds):
    scores = np.zeros(len(y))
    results = []
    for k in range(5):
        held = folds == k
        estimator = clone(model).fit(X[~held],y[~held])
        s = score(estimator,X[held])
        scores[held] = s
        t = threshold(y[held],s,CAP)
        results.append([float(np.mean(s[y[held]==1]>=t)) if t is not None else 0.,
                        float(average_precision_score(y[held],s))])
    a = np.array(results)
    return scores, dict(recall=float(a[:,0].mean()),sd=float(a[:,0].std()),
                        ap=float(a[:,1].mean()), folds=results)


def save(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False),encoding="utf8")


def fit(model, cols, frame, x, folder, name, *, fit_params=None):
    train, cal, val = [frame.split.eq(s).to_numpy() for s in ("train","calibration","validation")]
    y = frame.label.to_numpy(dtype=int)
    X = x[:,cols]
    if not np.isfinite(X).all():
        raise ValueError("Missing feature values")
    fitted = clone(model).fit(X[train], y[train], **(fit_params or {}))
    def raw(z):
        s = score(fitted,z)
        if hasattr(fitted,"decision_function"):
            return s[:,None]
        s = np.clip(s.astype(float),1e-7,1-1e-7)
        return np.log(s/(1-s))[:,None]
    calibration = LogisticRegression(alpha=1e-4, max_iter=2000).fit(raw(X[cal]), y[cal])
    v = X[val]
    p = calibration.predict_proba(raw(v))[:,1]
    t = threshold(y[val], p, CAP)
    result = metrics(y[val],p,t)
    times = []
    for i in range(min(200,len(v))):
        start = time.perf_counter()
        calibration.predict_proba(raw(v[i:i+1]))
        times.append((time.perf_counter()-start)*1000)
    result["model_p95_ms"] = float(np.quantile(times,.95))
    result["support"] = dict(train=int(train.sum()), calibration=int(cal.sum()),validation=int(val.sum()))
    result["features"] = [NAMES[i] for i in cols]
    path = folder / (name+".joblib")
    joblib.dump(dict(model=fitted,calibration=calibration,threshold=t,columns=cols,
                      names=result["features"],status="RESEARCH_ONLY"),path,compress=3)
    result["sha256"] = digest(path)
    if name == "E03":
        booster = fitted.get_booster()
        dm = DMatrix(v,nthread=THREADS)
        contrib = booster.predict(dm,pred_contribs=True)
        error = abs(contrib.sum(axis=1)-booster.predict(dm,output_margin=True))
        if error.max()>1e-3:
            raise ValueError("TreeSHAP additivity check failed")
        result["shap_max_error"]=float(error.max())
        np.save(folder/"E03-tree-shap.npy",contrib)
        result["top_mean_abs_shap"] = dict(sorted(
            zip(result["features"],np.abs(contrib[:,:-1]).mean(axis=0).tolist()),
            key=lambda a:-a[1])[:10])
    print(name, {k:round(result[k],5) for k in ("macro_f1","recall","fpr","pr_auc","brier")
                 if k in result}, flush=True)
    return result, p


def main(source):
    meta, df, x = load(source)
    run_id = datetime.now(timezone.utc).strftime("baseline-%Y%m%dT%H%M%SZ")
    folder = Path("artifacts/runs")/run_id
    folder.mkdir(parents=True)
    print(folder,flush=True)
    report = dict(run_id=run_id,code_ref=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
                  python=platform.python_version(), platform=platform.platform(),lock=digest(Path("uv.lock")),
                  config=CONFIG,manifest=digest(source/"manifest.json"),source=str(source),
                  revision=REV,split_hash=meta["checksums"]["splits.csv"],extractor=meta["extractor"],
                  schema=meta["schema"],stage="research_validation_only",cv={},validation={})
    models = candidates()
    train = df.split.eq("train").to_numpy()
    folds = df.fold.to_numpy()[train]
    y = df.label.to_numpy(dtype=int)[train]
    oof = df.loc[train,["snapshot_id","fold"]].copy()
    for name, model in models.items():
        start=time.perf_counter()
        oof[name], cv = cross_validate(model,x[train,:28],y,folds)
        cv["seconds"]=round(time.perf_counter()-start,3)
        report["cv"][name] = cv
        print(name,cv["recall"],cv["ap"],cv["seconds"],flush=True)
        save(folder/"run.json",report)
    oof.to_parquet(folder/"oof.parquet",index=False)
    report["top3"]=sorted(models,key=lambda n:(report["cv"][n]["recall"], report["cv"][n]["ap"]),reverse=True)[:3]
    print("TOP3",report["top3"],flush=True)
    # Fixed matched-sample comparisons on the train folds only.
    paired = df.coverage.eq(62).to_numpy()
    subset = paired & train
    report["group_cv"]={}
    for key in dict.fromkeys([*report["top3"],"E02"]):
        report["group_cv"][key]={}
        for label, cols in PAIR.items():
            _, estimates = cross_validate(models[key], x[subset][:,cols],
                         df.label.to_numpy(dtype=int)[subset],df.fold.to_numpy()[subset])
            report["group_cv"][key][label]=estimates
        print("paired",key,flush=True)
        save(folder/"run.json",report)
    valset = df.split.eq("validation")
    predictions = df.loc[valset,["snapshot_id","group_id","label","lang","date","coverage"]].copy()
    for key in ["E01","E02"]:
        res, p = fit(models[key],URL,df,x,folder,key)
        report["validation"][key]=res
        predictions[key]=p
    pair_df = df[paired]
    matched = pair_df[pair_df.split=="validation"]
    pred = {}
    for key, cols in PAIR.items():
        res,p = fit(models["E02"],cols,pair_df,x[paired],folder,key)
        report["validation"][key]=res
        predictions.loc[matched.index,key]=p
        if res.get("threshold") is not None:
            pred[key]=p>=res["threshold"]
    if pred:
        report["paired_ci"]=group_ci(matched.label.to_numpy(),pred,matched.group_id.to_numpy(),
                                     CONFIG["bootstrap"],SEED)
    predictions.to_parquet(folder/"validation.parquet",index=False)
    save(folder/"run.json",report)
    print("completed",run_id,flush=True)


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("data/splits")/CACHE.name/"pilot")
    with threadpool_limits(limits=THREADS):
        main(parser.parse_args().data)
