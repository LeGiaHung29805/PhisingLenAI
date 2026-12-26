"""Frozen external inference only. No fitting, network, URL or document inputs."""
import hashlib
import json
from pathlib import Path
import time

import catboost
import joblib
import numpy as np
import pandas as pd
from scipy.sparse import load_npz,hstack
from scipy.special import logit,expit
import sklearn
from sklearn.metrics import confusion_matrix,roc_auc_score,precision_score,f1_score,average_precision_score
from threadpoolctl import threadpool_limits


def verified(name,sha):
    path, = Path("/kaggle/input").rglob(name)
    with path.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==sha,name
    return path


def measures(y,p,d):
    tn,fp,fn,tp = confusion_matrix(y,d,labels=[0,1]).ravel()
    return dict(n=len(y),tp=tp,fp=fp,tn=tn,fn=fn,recall=tp/(tp+fn),fpr=fp/(tn+fp),
                precision=precision_score(y,d,zero_division=0),f1=f1_score(y,d,zero_division=0),
                macro_f1=f1_score(y,d,average="macro",zero_division=0),
                roc_auc=roc_auc_score(y,p),ap=average_precision_score(y,p))


def interval(y,g,d):
    # Resample intact connected groups. d is the average decision per page across locked models.
    _,ix = np.unique(g,return_inverse=True)
    ix = ix.ravel()
    rng = np.random.default_rng(750)
    stats = np.stack([np.bincount(ix,weights=t) for t in (y,1-y,y*d,(1-y)*d)],axis=1)
    values = []
    for _ in range(40):
        pos,neg,tp,fp = stats[rng.integers(len(stats),size=(50,len(stats)))].sum(axis=1).T
        ok = (pos>0)&(neg>0)
        values.extend(zip(tp[ok]/pos[ok],fp[ok]/neg[ok]))
    lo,hi = np.quantile(values,[.025,.975],axis=0)
    return dict(groups=len(stats),draws=len(values),recall_low=lo[0],recall_high=hi[0],fpr_low=lo[1],fpr_high=hi[1])


def main():
    start = time.monotonic()
    assert sklearn.__version__==SK and catboost.__version__==CBV
    inp = np.load(verified("comp075.npz",DATA["files"]["comp075.npz"]),allow_pickle=False)
    counts = load_npz(verified("comptext.npz",DATA["files"]["comptext.npz"]))
    a,x,z,mask = (inp[k] for k in ["a","x","z","full"])
    assert len(a)==DATA["all"]["n"] and x.shape==(mask.sum(),62) and z.shape==(mask.sum(),21)
    b1 = joblib.load(verified(B1["artifact"],B1["sha256"]))
    assert b1["policy_sha"]==B1["policy_sha"]==DATA["policy_sha"]
    assert b1["thresholds"]["b1"]==B1["threshold"]
    b3 = joblib.load(verified("research016.joblib",B3["bundle_sha256"]))
    assert b3["b3"]==B3["b3"] and b3["thresholds"]==B3["thresholds"]["primary"]
    cb = catboost.CatBoostClassifier()
    cb.load_model(str(verified("frozen016.cbm",b3["b3"]["cbm_sha"])))
    p = b1["logistic"].predict_proba(margins(b1["b1"],counts,a))[:,1]
    q = b3_score(cb,x,b3["b3"])
    t,u = B1["threshold"],b3["thresholds"]["b3"]
    mixed = p.copy()
    mixed[mask] = q
    rows,decisions = [],{}
    # Complete every prediction before using external labels for metrics.
    predictions = [("B1_022",0,0,p,p>=t,t),("B3_016",0,0,mixed,mixed>=np.where(mask,u,t),u)]
    raw = margins(joblib.load(verified("base075.joblib",PINS["base075.joblib"])),counts,a)
    frozen = joblib.load(verified("folds075.joblib",PINS["folds075.joblib"]))
    assert len(set((s,k,arm) for s,k,arm,*_ in frozen))==len(frozen)==50
    for seed,k,arm,cuts,model,tree,platt in frozen:
        assert cuts["W50"]==CUTS[seed,k,"W50"] and cuts["B1"]==CUTS[seed,k,"B1"]
        prob = model.predict_proba(raw)[:,1]
        features = x if arm=="pilot" else np.column_stack((x,z))
        value = logit(np.clip(tree.predict_proba(features)[:,1],1e-7,1-1e-7))
        prob[mask] = .5*prob[mask]+.5*platt.predict_proba(value[:,None])[:,1]
        d = prob>=np.where(mask,cuts["W50"],cuts["B1"])
        predictions.append(("W50" if arm=="pilot" else "W50_073",seed,k,prob,d,cuts["W50"]))
    y,g = inp["y"].astype(int),inp["g"]
    assert np.isin(y,[0,1]).all() and y.sum()==DATA["all"]["positive"]
    for name,seed,k,prob,d,cut in predictions:
        assert np.isfinite(prob).all()
        decisions.setdefault(name,[]).append(d)
        for subset,m in [("html",mask),("all",np.ones(len(y),bool))]:
            label = "B3_fallback_B1" if name=="B3_016" and subset=="all" else name
            rows.append(dict(route=label,subset=subset,seed=seed,fold=k,threshold=cut,
                             **measures(y[m],prob[m],d[m])))
    result = pd.DataFrame(rows)
    result.to_csv("decisions075.csv",index=False)
    means = result.drop(columns=["seed","fold","threshold"]).groupby(["subset","route"]).mean()
    ci = []
    for name,ds in decisions.items():
        for subset,m in [("html",mask),("all",np.ones(len(y),bool))]:
            label = "B3_fallback_B1" if name=="B3_016" and subset=="all" else name
            ci.append(dict(subset=subset,route=label,**interval(y[m],g[m],np.mean(ds,axis=0)[m])))
    means = means.join(pd.DataFrame(ci).set_index(["subset","route"]))
    means.to_csv("summary075.csv")
    print(means.to_string(),flush=True)
    run = dict(spec="6770504",seconds=time.monotonic()-start,sklearn=SK,catboost=CBV,
               source=DATA,b1=B1,b3=B3,pins=PINS,iterations=0,bootstrap=2000,seed=750)
    Path("config075.json").write_text(json.dumps(run,indent=2))
    print("DONE",run["seconds"],flush=True)
