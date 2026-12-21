"""Nested B1 stability and B3 replay. No independent confirmation or test labels."""
import catboost
import hashlib
import json
from pathlib import Path
import time

import joblib
import numpy as np
import pandas as pd
import sklearn
from scipy.sparse import hstack, load_npz, vstack
from scipy.special import expit, logit
from sklearn.base import clone
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.model_selection import GroupKFold
from sklearn.svm import LinearSVC
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.metrics import confusion_matrix, f1_score, log_loss
from sklearn.preprocessing import StandardScaler
from phisingml.training.train_021 import trial_weights
from threadpoolctl import threadpool_limits

from eval.ml.evaluate import group_ci, metrics
from phisingml.training.scale_011 import digest, checked, load_inputs
from phisingml.training.b1_026 import weighted, margins
from phisingml.training.kaggle_005 import choose

from phisingml.training.calibrate_016 import score, pilot_validation, b3_score
from phisingml.training.evaluate_017 import verified

from phisingml.datasets.patch_020 import fingerprints


from phisingml.training.train_020 import patches, apply_patch

ROOT = None

CFG = None
AUDIT = None
LOCK = None
PILOT = None

START = time.monotonic()


def usage():
    import resource
    return dict(seconds=time.monotonic()-START, cpu_seconds=time.process_time(),
                peak_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)


def log(*args):
    print(*args, usage(), flush=True)





from phisingml.training.train_023 import prepare

CHANNELS = None
FEATURE_SHA = None
from phisingml.training.train_026 import mapping, remap, fit_linear
from phisingml.training.b1_027 import triple, combine, fusion_parts

SECOND = None
AVG = None
METHODS = ("022","AVG")
LIMITS = ("primary","guard")


def partition(pool,g,fold):
    ids = np.random.default_rng(42+fold).permutation(np.unique(g[pool]))
    n = len(ids)//20
    if n==0:
        raise ValueError("Too few groups")
    return tuple(pool[np.isin(g[pool],part)] for part in (ids[2*n:],ids[:n],ids[n:2*n]))


def budgets(n):
    if n<=0:
        raise ValueError("No negatives")
    return dict(primary=(2*n-1)//100,guard=18*n//1000)


def paired_ci(y,g,pred,draws=2000):
    _,ids = np.unique(g,return_inverse=True)
    b = np.stack([np.bincount(ids,weights=m) for label in (1,0)
                  for m in ((y==label),(y==label)&pred[0],(y==label)&pred[1])],axis=1)
    rng = np.random.default_rng(42)
    result = []
    for _ in range(draws):
        p,a,c,n,b0,d = b[rng.integers(0,len(b),len(b))].sum(axis=0)
        if p and n:
            result.append([a/p,b0/n,c/p,d/n,(c-a)/p,(d-b0)/n])
    assert len(result)==draws
    return dict(zip(("022_recall","022_fpr","AVG_recall","AVG_fpr","delta_recall","delta_fpr"),
                    np.quantile(result,[.025,.975],axis=0).T.tolist()))


def measure(y,pred):
    tn,fp,fn,tp = map(int,confusion_matrix(y,pred,labels=[0,1]).ravel())
    return dict(n=len(y),tn=tn,fp=fp,fn=fn,tp=tp,recall=tp/(tp+fn),fpr=fp/(fp+tn),
                passed=10*tp>=9*(tp+fn) and 50*fp<fp+tn)


def changes(y,pred):
    added = ~pred[0]&pred[1]
    lost = pred[0]&~pred[1]
    return dict(rescued=int(sum(added&(y==1))),lost=int(sum(lost&(y==1))),
                added_fp=int(sum(added&(y==0))),removed_fp=int(sum(lost&(y==0))))


def inputs(method,z):
    return z[:,[0,2]] if method=="022" else combine("AVG",z)


def evaluate(old,new,a,y,g,template):
    seen = np.zeros(len(y),int)
    decisions = {k:np.zeros((2,len(y)),bool) for k in LIMITS}
    splits,history,metrics_rows,delta = [],[],[],[]
    for f,(pool,held) in enumerate(GroupKFold(n_splits=5).split(a,y,g)):
        fit,cal,tune = partition(pool,g,f)
        blocks = (fit,cal,tune,held)
        assert np.array_equal(np.sort(np.concatenate(blocks)),np.arange(len(y)))
        assert sum(len(np.unique(g[ix])) for ix in blocks)==len(np.unique(g))
        for part,ix in zip(("fit","calibration","threshold","held"),blocks):
            assert set(y[ix])=={0,1}
            splits.append(dict(fold=f,part=part,n=len(ix),positive=int(y[ix].sum()),groups=len(np.unique(g[ix])),
                               sha256=hashlib.sha256(ix.astype("<i8").tobytes()).hexdigest()))
        seen[held] += 1
        w = trial_weights("B",y[fit],a[fit])
        trees = ExtraTreesClassifier(**CFG["forest"]).fit(a[fit],y[fit],sample_weight=w)
        models = (fit_linear(old[fit],a[fit],y[fit],w,trees,"022"),
                  fit_linear(new[fit],a[fit],y[fit],w,trees,"P"))
        def scores(ix):
            return triple(models,(old[ix],new[ix]),a[ix])
        zcal,ztune = scores(cal),scores(tune)
        limits = budgets(int((y[tune]==0).sum()))
        frozen = {}
        for method in METHODS:
            layer = clone(template).fit(inputs(method,zcal),y[cal])
            assert layer[-1].n_iter_[0] < layer[-1].max_iter
            pt = layer.predict_proba(inputs(method,ztune))[:,1]
            cuts = {k:float(choose(y[tune],pt,v)) for k,v in limits.items()}
            assert all(int(sum((pt>=cuts[k])&(y[tune]==0)))<=v for k,v in limits.items())
            frozen[method] = layer,cuts
            log("LOCK",f,method,cuts,limits)
        zh = scores(held)
        for i,method in enumerate(METHODS):
            layer,cuts = frozen[method]
            for part,ix,z in [("calibration",cal,zcal),("threshold",tune,ztune),("held",held,zh)]:
                p = layer.predict_proba(inputs(method,z))[:,1]
                for k,t in cuts.items():
                    row = dict(fold=f,model=method,part=part,limit=k,budget=limits[k],
                               svm022_iter=int(models[0][3].n_iter_),svm026_iter=int(models[1][3].n_iter_),
                               trees=len(trees.estimators_),logistic_iter=int(layer[-1].n_iter_[0]),
                               **score(y[ix],p,t),**usage())
                    history.append(row)
                    if part=="held":
                        decisions[k][i,held] = p>=t
                        m = measure(y[held],p>=t)
                        metrics_rows.append(dict(fold=f,model=method,limit=k,threshold=t,**m))
                        log("HELD",f,method,k,m)
        for k,v in decisions.items():
            delta.append(dict(fold=f,limit=k,**changes(y[held],v[:,held])))
        log("FOLD",f)
    assert (seen==1).all()
    ci = {}
    for k,v in decisions.items():
        for i,method in enumerate(METHODS):
            metrics_rows.append(dict(fold="all",model=method,limit=k,**measure(y,v[i])))
        delta.append(dict(fold="all",limit=k,**changes(y,v)))
        ci[k] = paired_ci(y,g,v)
        log("POOLED",k,metrics_rows[-2:],delta[-1],ci[k])
    for name,rows in [("splits",splits),("history",history),("metrics",metrics_rows),("changes",delta)]:
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    import matplotlib.pyplot as plt
    fig,axes = plt.subplots(2,2,figsize=(11,7),layout="constrained")
    for col,k in enumerate(LIMITS):
        for ax,key,target in zip(axes[:,col],("recall","fpr"),(90,2)):
            for method in METHODS:
                vals = [100*r[key] for r in metrics_rows if r["limit"]==k and r["model"]==method and r["fold"]!="all"]
                ax.plot(range(1,6),vals,marker="o",label=method)
            ax.axhline(target,color="gray",linestyle="--")
            ax.set(title=k+" | "+key+" (%)",xlabel="Outer fold",xticks=range(1,6))
            ax.legend()
    fig.savefig("stability.png",dpi=140)
    return ci


def run():
    global LOCK, PILOT
    LOCK, PILOT = CFG["lock"], CFG["pilot"]
    path = verified("research022.joblib", CFG["bundle_sha256"])
    cbm = verified("frozen016.cbm", CFG["b3"]["cbm_sha"])
    assert sklearn.__version__ == CFG["sklearn"] and catboost.__version__ == CFG["catboost"]
    saved = joblib.load(path)
    assert saved["thresholds"] == CFG["thresholds"]
    assert saved["extractor"] == AUDIT["extractor"] == LOCK["extractor"]
    model = catboost.CatBoostClassifier()
    model.load_model(str(cbm))
    u = saved["thresholds"]["b3"]
    y, groups, splits, n, lex, num = load_inputs()
    tr, cal, val = [np.flatnonzero(splits == k) for k in ("train","calibration","validation")]
    for tag, ix in zip(("train","calibration","validation"), (tr,cal,val)):
        assert LOCK["summary"][tag] == dict(n=len(ix),positive=int(y[ix].sum()),groups=len(np.unique(groups[ix])))
    py, full, plex, pa, abc, phash = pilot_validation()
    assert phash == CFG["pilot_split"]
    raw, pilot_raw = num, pa
    lookup = patches(["dev020"])
    lex,num = apply_patch(lex,raw,lookup,splits!="confirmation")
    plex,pa = apply_patch(plex,pilot_raw,lookup,np.ones(len(py),bool))
    del lookup
    q = b3_score(model,abc,CFG["b3"])
    assert saved["policy_sha"] == ROOT["policy_sha"] and saved["policy"] == ROOT["policy"]
    assert CFG["normalization"] == ROOT and CFG["b3"] == saved["b3"]
    second = joblib.load(verified("research026.joblib",SECOND["bundle_sha256"]))
    avg = joblib.load(verified("research027.joblib",AVG["bundle_sha256"]))
    assert avg["trial"]=="AVG" and second["trial"]=="P"
    assert avg["features_sha"]==FEATURE_SHA and avg["channel_sha"]==second["features_sha"]==SECOND["features_sha"]
    assert avg["thresholds"]==AVG["thresholds"] and avg["b3"]==saved["b3"]
    lookup = mapping()
    hpval = remap(lookup,lex[val],num[val])
    hppilot = remap(lookup,plex,pa)
    replay = []
    for name,text,hp,a,truth,expected in [
            ("validation",lex[val],hpval,num[val],y[val],[(802,60),(810,61)]),
            ("pilot",plex,hppilot,pa,py,[(498,15),(496,16)])]:
        z = triple((saved["b1"],second["b1"]),(text,hp),a)
        for method,bundle,counts in zip(METHODS,(saved,avg),expected):
            p = bundle["logistic"].predict_proba(inputs(method,z))[:,1]
            if method=="AVG":
                np.testing.assert_allclose(p,fusion_parts(avg,(text,hp),a)["combined"],rtol=0,atol=1e-12)
            m = score(truth,p,bundle["thresholds"]["b1"])
            assert (m["tp"],m["fp"])==counts
            replay.append(dict(source=name,model=method,**m))
    b3 = score(py[full],q,u)
    assert [b3[k] for k in ("tp","fp","tn","fn")]==[501,12,920,110]
    replay.append(dict(source="pilot",model="B3",**b3))
    pd.DataFrame(replay).to_csv("replay.csv",index=False)
    log("REPLAY",replay)
    template = clone(saved["logistic"])
    hp = remap(lookup,lex[tr],num[tr])
    del avg,second,saved,lookup,bundle
    config = dict(run="028",device="CPU",seed=42,timeout_s=1800,sklearn=sklearn.__version__,
                  catboost=catboost.__version__,numpy=np.__version__,lock=LOCK,normalization=ROOT,
                  pilot_split=phash,b3=CFG["b3"],baseline_sha=CFG["bundle_sha256"],
                  second_sha=SECOND["bundle_sha256"],avg_sha=AVG["bundle_sha256"],
                  svm=CFG["svm"],forest=CFG["forest"],fusion=CFG["trials"]["interaction"],
                  tfidf=TfidfTransformer(sublinear_tf=True).get_params(),channels=CHANNELS,
                  min_df=2,numeric_scale=.12,folds=5,inner_group_fraction=.05,bootstrap=2000,
                  limits=["strictly below 2%","at most 1.8%"],nonroot_positive_factor=3)
    log("CONFIG",config)
    smoke = np.r_[tr[y[tr]==0][:32],tr[y[tr]==1][:32]]
    probe = ExtraTreesClassifier(n_estimators=2,random_state=42).fit(num[smoke],y[smoke])
    assert np.isfinite(probe.predict_proba(num[smoke])).all()
    config["ci"] = evaluate(lex[tr],hp,num[tr],y[tr],groups[tr],template)
    config.update(usage())
    Path("hyperparameters.json").write_text(json.dumps(config,indent=2))
    log("DONE")


if __name__ == "__main__":
    with threadpool_limits(1):
        run()
