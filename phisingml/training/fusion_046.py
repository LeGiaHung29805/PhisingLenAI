"""Nested paired fusion on pilot train only."""
import hashlib
import json
from pathlib import Path
import time

import catboost
import numpy as np
import pandas as pd
import sklearn
from scipy.sparse import hstack, load_npz, vstack
from scipy.special import logit
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, brier_score_loss, confusion_matrix,
                             f1_score, log_loss, roc_auc_score)
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline, make_union
from sklearn.preprocessing import PolynomialFeatures, SplineTransformer, StandardScaler
from sklearn.svm import LinearSVC
from threadpoolctl import threadpool_limits

# CONTRACT

CB = dict(iterations=180, depth=6, learning_rate=.08, random_seed=42, thread_count=2,
          allow_writing_files=False, verbose=False)
LR = dict(max_iter=2000, random_state=42)
WEIGHTS = (.25, .5, .75)


def inputs():
    path = verified("phresh005.parquet", PILOT["phresh005.parquet"])
    info = json.loads(path.with_name("source.json").read_bytes())
    assert info["revision"] == LOCK["revision"] and info["split_hash"] == CFG["pilot_split"]
    keys = np.load(verified("intl-keys.npz", PILOT["intl-keys.npz"]))
    ix = np.flatnonzero(keys["splits"] == "train")
    df = pd.read_parquet(path).iloc[ix]
    for k, col in zip(("groups","labels","splits"), ("group_id","label","split")):
        assert np.array_equal(keys[k][ix].astype(str), df[col].to_numpy().astype(str))
    g = keys["groups"][ix]
    assert not np.intersect1d(g, keys["groups"][keys["splits"] != "train"]).size
    y = df.label.to_numpy(dtype=int)
    full = df.coverage.eq(62).to_numpy()
    print("TRAIN", len(ix), len(np.unique(g)), y.sum(), full.sum(), flush=True)
    assert (len(ix),len(np.unique(g)),y.sum(),full.sum()) == (10889,9169,4297,10787)
    abc = np.full((len(ix),62), np.nan, np.float32)
    abc[full] = np.stack(df.loc[full,"features"])
    a = np.stack([v[:28] for v in df.features]).astype("float32")
    assert np.isfinite(abc[full]).all() and np.isfinite(a).all()
    text = load_npz(verified("intl.npz", PILOT["intl.npz"]))[ix]
    text,a = apply_patch(text,a,patches(["dev020"]),np.ones(len(y),bool))
    return y,g,full,text,a,abc


def partition(g, parent, *blocks):
    assert np.array_equal(np.sort(parent), np.sort(np.concatenate(blocks)))
    assert len(np.unique(g[parent])) == sum(len(np.unique(g[b])) for b in blocks)


def folds(g):
    rows = np.arange(len(g))
    for pool,held in GroupKFold(5).split(rows,groups=g):
        cuts = list(GroupKFold(8).split(pool,groups=g[pool]))
        cal,tune = (pool[cuts[i][1]] for i in (0,1))
        learn = np.setdiff1d(pool,np.r_[cal,tune])
        partition(g,rows,learn,cal,tune,held)
        inner = [(learn[i],learn[j]) for i,j in GroupKFold(3).split(learn,groups=g[learn])]
        for fit,val in inner:
            partition(g,learn,fit,val)
        partition(g,learn,*(val for _,val in inner))
        yield learn,cal,tune,held,inner


def cut(y,p,budget):
    assert np.isfinite(p).all() and budget >= 0
    negatives = np.sort(p[y==0])
    floor = negatives[-1-budget] if len(negatives)>budget else -np.inf
    hits = p[(y==1)&(p>floor)]
    return float(hits.min() if hits.size else np.nextafter(p.max(),np.inf))


def combine(z,full,model):
    p = z[:,0]
    out = dict(B1=p,B3_first=np.where(full,z[:,1],p))
    for w in WEIGHTS:
        out[f"W{int(w*100)}"] = w*p+(1-w)*out["B3_first"]
    out["Logistic"] = p.copy()
    out["Logistic"][full] = model.predict_proba(z[full])[:,1]
    for values in out.values():
        values[~full] = p[~full]
        assert np.isfinite(values).all()
    return out


def decide(y,full,scores):
    # Only tuning labels are passed. Scores have tuning rows followed by held rows.
    n = len(y)
    budget = (sum(y==0)-1)//50
    f = full[:n]
    thresholds = {"B1":cut(y,scores["B1"][:n],budget)}
    base = scores["B1"] >= thresholds["B1"]
    remaining = budget - sum(base[:n] & ~f & (y==0))
    preds = {"B1":base}
    for name,p in scores.items():
        if name != "B1":
            thresholds[name] = cut(y[f],p[:n][f],remaining)
            preds[name] = np.where(full,p>=thresholds[name],base)
        assert sum(preds[name][:n] & (y==0)) <= budget
    preds.update(OR=base|preds["B3_first"],AND=base&preds["B3_first"])
    return thresholds,preds


def counts(y,p):
    tn,fp,fn,tp = confusion_matrix(y,p,labels=[0,1]).ravel()
    return dict(n=len(y),tp=tp,fp=fp,tn=tn,fn=fn,
                recall=tp/(tp+fn) if tp+fn else None,fpr=fp/(fp+tn) if fp+tn else None)


def run():
    start = time.monotonic()
    assert sklearn.__version__==CFG["sklearn"] and catboost.__version__==CFG["catboost"]
    cfg = dict(CFG,device="CPU",spec="88f16b3",cat_params=CB,lr=LR,meta_C=1,platt_C=10000,
               interaction_C=10,weights=WEIGHTS,outer=5,inner=3,partition=8,nonroot_positive=3)
    print("CONFIG",json.dumps(cfg),flush=True)
    y,g,full,text,a,abc = inputs()
    history,splits,detail,models = [],[],[],[]
    decisions,probs = {},{}
    seen = np.zeros(len(y),int)

    def record(name,ix):
        splits.append(dict(fold=k,role=name,n=len(ix),groups=len(np.unique(g[ix])),
                           positives=y[ix].sum(),html=full[ix].sum(),
                           sha256=hashlib.sha256(ix.astype("<i8").tobytes()).hexdigest()))

    def fit_pair(train,cal,target,step):
        tick = time.monotonic()
        w = trial_weights("B",y[train],a[train])
        keep,tf,scaler,x = prepare(text[train],a[train])
        svm = LinearSVC(**CFG["svm"]).fit(x,y[train],sample_weight=w)
        assert svm.n_iter_ < svm.max_iter
        trees = ExtraTreesClassifier(**CFG["forest"]).fit(a[train],y[train],sample_weight=w)

        def raw(ix):
            return margins((keep,tf,scaler,svm,trees),text[ix],a[ix])

        b1 = dict(candidates())["interaction"].fit(raw(cal),y[cal])
        tr,ca = train[full[train]],cal[full[cal]]
        cb = catboost.CatBoostClassifier(**CB).fit(abc[tr],y[tr])

        def logits(ix):
            return logit(np.clip(cb.predict_proba(abc[ix])[:,1],1e-7,1-1e-7))[:,None]

        b3 = LogisticRegression(C=10000,**LR).fit(logits(ca),y[ca])
        z = np.full((len(target),2),np.nan)
        z[:,0] = b1.predict_proba(raw(target))[:,1]
        mask = full[target]
        z[mask,1] = b3.predict_proba(logits(target[mask]))[:,1]
        loss = cb.get_evals_result()["learn"]["Logloss"]
        row = dict(fold=k,step=step,train=len(train),html=len(tr),cal=len(cal),cal_html=len(ca),
                   target=len(target),svm_iter=svm.n_iter_,trees=len(trees.estimators_),
                   cb_iter=cb.tree_count_,b1_iter=b1[-1].n_iter_[0],b3_iter=b3.n_iter_[0],
                   seconds=time.monotonic()-tick,**{f"loss_{i}":loss[i-1] for i in (1,60,120,180)})
        print("FIT",row,flush=True)
        history.append(row)
        return z

    for k,(learn,cal,tune,held,inner) in enumerate(folds(g),1):
        print("FOLD",k,flush=True)
        for name,ix in zip(("learn","cal","tune","held"),(learn,cal,tune,held)):
            record(name,ix)
        z = np.full((len(y),2),np.nan)
        for i,(train,val) in enumerate(inner,1):
            record(f"train{i}",train)
            record(f"val{i}",val)
            z[val] = fit_pair(train,cal,val,i)
        m = learn[full[learn]]
        lr = LogisticRegression(C=1,**LR).fit(z[m],y[m])
        models.append(dict(fold=k,n=len(m),b1=lr.coef_[0,0],b3=lr.coef_[0,1],
                           intercept=lr.intercept_[0],iterations=lr.n_iter_[0]))
        target = np.r_[tune,held]
        scores = combine(fit_pair(learn,cal,target,4),full[target],lr)
        cuts,preds = decide(y[tune],full[target],scores)
        seen[held] += 1
        for name,p in preds.items():
            decisions.setdefault(name,np.zeros(len(y),bool))[held] = p[len(tune):]
            if name in scores:
                probs.setdefault(name,np.zeros(len(y)))[held] = scores[name][len(tune):]
            for part,ix,v in (("tune",tune,p[:len(tune)]),("held",held,p[len(tune):])):
                detail.append(dict(fold=k,part=part,route=name,threshold=cuts.get(name),**counts(y[ix],v)))
    assert (seen==1).all()
    metrics,changes,quality = [],[],[]
    for part,mask in (("all",seen==1),("html",full),("missing",~full)):
        pred = {n:p[mask] for n,p in decisions.items()}
        t = y[mask]
        if part=="missing":
            assert all(np.array_equal(p,pred["B1"]) for p in pred.values())
            metrics.append(dict(part=part,route="B1",groups=len(np.unique(g[mask])),**counts(t,pred["B1"])))
            continue
        metrics.extend(compare(part,t,g[mask],pred))
        for ref in ("B1","B3_first","OR"):
            for name,p in pred.items():
                changes.append(dict(part=part,reference=ref,route=name,**outcomes(t,pred[ref],p)))
        for name,p in probs.items():
            v = p[mask]
            bins = np.minimum((v*10).astype(int),9)
            quality.append(dict(part=part,route=name,ap=average_precision_score(t,v),
                                auc=roc_auc_score(t,v),brier=brier_score_loss(t,v),
                                logloss=log_loss(t,v),ece=np.abs(np.bincount(bins,weights=v-t)).sum()/len(t)))
    for name,rows in dict(metrics=metrics,changes=changes,scores=quality,history=history,
                          splits=splits,folds=detail,fusion=models).items():
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    cfg["seconds"] = time.monotonic()-start
    Path("hyperparameters.json").write_text(json.dumps(cfg,indent=2))
    print("DONE",cfg["seconds"],flush=True)


if __name__=="__main__":
    with threadpool_limits(limits=2):
        run()
