"""Fixed-threshold paired development audit."""
import hashlib
import json
from pathlib import Path
import time

import catboost
import joblib
import numpy as np
import pandas as pd
import sklearn
from scipy.sparse import hstack, load_npz, vstack
from scipy.special import expit, logit
from sklearn.metrics import (average_precision_score, brier_score_loss, confusion_matrix,
                             f1_score, roc_auc_score)

# CONTRACT


def routes(b1,b3,full):
    assert len(b1)==len(full) and full.dtype==bool and len(b3)==full.sum()
    fallback = b1.copy()
    fallback[full] = b3
    return dict(B1=b1,B3_first=fallback,OR=b1|fallback,AND=b1&fallback)


def outcomes(y,b1,b3):
    return dict(n=len(y),positive=int(y.sum()),negative=int(sum(y==0)),
                rescued=int(sum((y==1)&~b1&b3)),lost=int(sum((y==1)&b1&~b3)),
                common_fn=int(sum((y==1)&~b1&~b3)),both_tp=int(sum((y==1)&b1&b3)),
                added_fp=int(sum((y==0)&~b1&b3)),fixed_fp=int(sum((y==0)&b1&~b3)),
                common_fp=int(sum((y==0)&b1&b3)),both_tn=int(sum((y==0)&~b1&~b3)))


def compare(part,y,g,preds):
    _,idx = np.unique(g,return_inverse=True)
    n = idx.max()+1
    sample = np.random.default_rng(42).integers(n,size=(2000,n))
    for name,p in preds.items():
        counts = np.stack([np.bincount(idx[mask],minlength=n) for mask in
                  ((y==1)&p,(y==0)&p,(y==0)&~p,(y==1)&~p)],axis=1)
        tp,fp,tn,fn = map(int,counts.sum(axis=0))
        a,b,c,d = counts[sample].sum(axis=1).T
        assert ((a+d)>0).all() and ((b+c)>0).all()
        boot = np.stack([a/(a+d),b/(b+c)])
        if name=="B1":
            ref = boot
        row = dict(part=part,route=name,n=len(y),groups=int(n),tp=tp,fp=fp,tn=tn,fn=fn,
                   recall=tp/(tp+fn),fpr=fp/(fp+tn),precision=tp/(tp+fp) if tp+fp else None,
                   macro_f1=f1_score(y,p,average="macro"),max_fp=(fp+tn-1)//50,
                   min_tp90=(9*(tp+fn)+9)//10)
        for k,values in zip(("recall","fpr","delta_recall","delta_fpr"),[*boot,*(boot-ref)]):
            row[k+"_lo"],row[k+"_hi"] = np.quantile(values,[.025,.975])
        print("ROUTE",row,flush=True)
        yield row


def slices(a):
    root,https = a[:,3]==1,a[:,21]==1
    yield "all",np.ones(len(a),bool)
    for name,m in dict(https=https,root=root,risk=a[:,25]>0,form=a[:,30]>0,
                       password=a[:,32]>0,cross_form=a[:,35]>0,redirect=(a[:,42]+a[:,43])>0).items():
        yield name,m
        yield "no_"+name,~m
    for name,m in (("https",https),("http",~https)):
        yield name+"_root",m&root
        yield name+"_other",m&~root


def run():
    start = time.monotonic()
    assert sklearn.__version__==CFG["sklearn"] and catboost.__version__==CFG["catboost"]
    saved = joblib.load(verified("research022.joblib",CFG["bundle_sha256"]))
    assert saved["thresholds"]==CFG["thresholds"] and saved["extractor"]==LOCK["extractor"]
    assert saved["policy_sha"]==ROOT["policy_sha"] and saved["b3"]==CFG["b3"]
    cb = catboost.CatBoostClassifier()
    cb.load_model(str(verified("frozen016.cbm",CFG["b3"]["cbm_sha"])))
    t,u = saved["thresholds"]["b1"],saved["thresholds"]["b3"]
    y,full,text,a,abc,phash = pilot_validation()
    assert phash==CFG["pilot_split"] and abc.shape==(1543,62)
    keys = np.load(checked("intl-keys.npz"))
    valid = keys["splits"]=="validation"
    g = keys["groups"][valid]
    assert not np.intersect1d(g,keys["groups"][~valid]).size
    text,a = apply_patch(text,a,patches(["dev020"]),np.ones(len(y),bool))
    p = saved["logistic"].predict_proba(margins(saved["b1"],text,a))[:,1]
    q = b3_score(cb,abc,CFG["b3"])
    assert np.isfinite(p).all() and np.isfinite(q).all()
    b1,b3 = p>=t,q>=u
    Y,G,P,A = y[full],g[full],p[full],b1[full]
    scores = []
    for part,name,truth,prob,cut in [("pilot","B1",y,p,t),("html","B1",Y,P,t),
                                     ("html","B3",Y,q,u),("missing","B1",y[~full],p[~full],t)]:
        scores.append(dict(part=part,model=name,**metrics(truth,prob,cut)))
    for r,expected in [(scores[0],(498,15,926,115)),(scores[2],(501,12,920,110))]:
        assert tuple(r[k] for k in ("tp","fp","tn","fn"))==expected
    print("REPLAY",scores,flush=True)
    html = dict(B1=A,B3=b3,OR=A|b3,AND=A&b3)
    rows = list(compare("html",Y,G,html))+list(compare("pilot",y,g,routes(b1,b3,full)))
    diag = []
    for name,m in slices(np.column_stack([a[full],abc[:,28:]])):
        row = outcomes(Y[m],A[m],b3[m])
        row.update(subset=name,groups=len(np.unique(G[m])))
        for label,key in [(1,"fn"),(0,"fp")]:
            ix = m&(Y==label)&(A!=label)&(b3!=label)
            row[key+"_groups"] = len(np.unique(G[ix]))
            row[key+"_near_b1"] = int(sum(ix&(abs(P-t)<=.05)))
            row[key+"_near_b3"] = int(sum(ix&(abs(q-u)<=.05)))
            row[key+"_far_both"] = int(sum(ix&(abs(P-t)>.05)&(abs(q-u)>.05)))
        diag.append(row)
    print("PAIRED",diag[0],flush=True)
    for key,data in [("metrics",rows),("scores",scores),("errors",diag)]:
        pd.DataFrame(data).to_csv(key+".csv",index=False)
    info = dict(run="045",spec="6c8ed64",seed=42,draws=2000,device="CPU",fit=False,
                seconds=time.monotonic()-start,numpy=np.__version__,config=CFG)
    Path("hyperparameters.json").write_text(json.dumps(info,indent=2))
    print("DONE",info["seconds"],flush=True)


if __name__=="__main__":
    run()
