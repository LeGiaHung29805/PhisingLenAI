"""Canonical B1 refit and B3 replay. No independent confirmation or test labels."""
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
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, log_loss
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC
from threadpoolctl import threadpool_limits

from eval.ml.evaluate import group_ci, metrics
from phisingml.training.scale_011 import digest, checked, load_inputs, margins
from phisingml.training.kaggle_005 import choose

from phisingml.training.calibrate_016 import cap, score, pilot_validation, b3_score, plot
from phisingml.training.evaluate_017 import verified

from phisingml.datasets.patch_020 import fingerprints
from phisingml.training.diagnose_019 import matched, fingerprint, counts

ROOT = None
PAIRS = None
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



def patches(names):
    rows, x, a = {}, [], []
    for name in names:
        def path(suffix):
            k = name+suffix
            return verified(k,ROOT["hashes"][k])
        data = np.load(path(".npz"))
        matrix = load_npz(path("-text.npz"))
        assert len(data["keys"]) == len(data["a"]) == matrix.shape[0]
        offset = sum(len(block) for block in a)
        for i,k in enumerate(data["keys"]):
            rows[k.decode()] = offset+i
        x.append(matrix)
        a.append(data["a"])
    return rows,vstack(x,format="csr"),np.vstack(a)


def apply_patch(text, a, lookup, allowed):
    index, x, numbers = lookup
    ix = np.flatnonzero(allowed & (a[:,3] == 0))
    keys = list(fingerprints(text[ix],a[ix]))
    pos = np.array([index.get(k,-1) for k in keys],dtype=int)
    print("PATCH",len(ix),"missing",int((pos<0).sum()),flush=True)
    assert (pos>=0).all()
    out = a.copy()
    out[ix] = numbers[pos]
    assert (out[allowed,3]>0).all() and np.all(out[ix,0] == a[ix,0]+1)
    assert np.array_equal(out[ix,1:3],a[ix,1:3])
    order = np.arange(len(a))
    order[ix] = len(a)+np.arange(len(ix))
    return vstack((text,x[pos]),format="csr")[order],out


def report(rows, name, y, raw, scores, thresholds):
    for comp,t in thresholds.items():
        pred = scores[comp] >= t
        path = np.select([raw[:,3]==0,(raw[:,3]==1)&(raw[:,5]==1)],["empty","slash"],"other")
        for level in ("all","empty","slash","other"):
            mask = np.ones(len(y),bool) if level=="all" else path==level
            if mask.any():
                rows.append(dict(source=name,component=comp,path=level,threshold=t,
                                 **counts(y[mask],pred[mask])))


def parts(saved,x,a):
    z = margins(saved["b1"],x,a)
    return dict(svm=z[:,0],trees=z[:,1],combined=saved["logistic"].predict_proba(z)[:,1])


def probabilities(saved, lex, a):
    return saved["logistic"].predict_proba(margins(saved["b1"], lex, a))[:, 1]


def run():
    global LOCK, PILOT
    LOCK, PILOT = CFG["lock"], CFG["pilot"]
    path = verified("research016.joblib", CFG["bundle_sha256"])
    cbm = verified("frozen016.cbm", CFG["b3"]["cbm_sha"])
    assert sklearn.__version__ == CFG["sklearn"] and catboost.__version__ == CFG["catboost"]
    saved = joblib.load(path)
    assert saved["thresholds"] == CFG["thresholds"]["primary"]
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
    for tag, truth, text, a, g, expected in [
            ("validation",y[val],lex[val],num[val],groups[val],[795,45,3045,115]),
            ("pilot",py,plex,pa,pg,[490,9,932,123])]:
        p = probabilities(saved,text,a)
        t = saved["thresholds"]["b1"]
        m = score(truth,p,t)
        assert [m[k] for k in ("tp","fp","tn","fn")] == expected
        log("REPLAY",tag,m)
    del saved
    raw, pilot_raw = num, pa
    lookup = patches(["dev020"])
    lex,num = apply_patch(lex,raw,lookup,splits!="confirmation")
    plex,pa = apply_patch(plex,pilot_raw,lookup,np.ones(len(py),bool))
    del lookup
    q = b3_score(model,abc,CFG["b3"])
    linear = LinearSVC(C=4, dual=True, max_iter=5000, random_state=42, class_weight=None)
    trees = ExtraTreesClassifier(n_estimators=400, min_samples_leaf=2, max_features="sqrt",
                                 warm_start=True, n_jobs=2, random_state=42)
    tf = TfidfTransformer(sublinear_tf=True)
    config = dict(run="020",seed=42,device="CPU",gpu="disabled",vram="N/A",timeout_s=1800,
                  sklearn=sklearn.__version__,numpy=np.__version__,catboost=catboost.__version__,
                  lock=LOCK,pilot=PILOT,b3=CFG["b3"],normalization=ROOT,svm=linear.get_params(),
                  forest=trees.get_params(),tfidf=tf.get_params(),min_df=2,numeric_scale=.12,
                  logistic=LogisticRegression(C=10000).get_params(),search="fixed root slash refit",
                  loss="evaluation log loss",pilot_split=phash)
    log("CONFIG",config)
    smoke = np.r_[tr[y[tr]==0][:32],tr[y[tr]==1][:32]]
    probe = ExtraTreesClassifier(n_estimators=2,random_state=42).fit(num[smoke],y[smoke])
    assert np.isfinite(probe.predict_proba(num[smoke])).all()
    keep = np.asarray((lex[tr] > 0).sum(axis=0)).ravel() >= 2
    text = tf.fit_transform(lex[tr][:, keep])
    scaler = StandardScaler().fit(num[tr])
    x = hstack([text,np.clip(scaler.transform(num[tr]),-5,5)*.12], format="csr")
    linear.fit(x,y[tr])
    log("SVM",linear.n_iter_,"/",linear.max_iter)
    assert linear.n_iter_ < linear.max_iter
    common = dict(run="020",seed=42,device="CPU",revision=LOCK["revision"])
    scale_hash = LOCK["hashes"]["split011.npz"]
    history, rows = [], []
    for step in (64,200,400):
        trees.set_params(n_estimators=step).fit(num[tr],y[tr])
        bundle = (keep,tf,scaler,linear,trees)
        zcal = margins(bundle,lex[cal],num[cal])
        logistic = LogisticRegression(C=10000).fit(zcal,y[cal])
        assert logistic.n_iter_[0] < logistic.max_iter
        prob = [logistic.predict_proba(margins(bundle,lex[ix],num[ix]))[:,1] for ix in (tr,cal,val)]
        t = choose(y[val],prob[2],cap(y[val],"primary"))
        for name, ix, p in zip(("train","calibration","validation"), (tr,cal,val), prob):
            row = dict(**common,model="B1",split=name,split_hash=scale_hash,trees=step,
                       svm_iter=int(linear.n_iter_),logistic_iter=int(logistic.n_iter_[0]),
                       **score(y[ix],p,t),**usage())
            log("STEP",step,name,row)
            history.append(row)
    plot(history)
    pd.DataFrame(history).to_csv("history.csv",index=False)

    target = Path("research020.joblib")
    joblib.dump(dict(policy=ROOT["policy"],policy_sha=ROOT["policy_sha"],b1=bundle, logistic=logistic, b3=CFG["b3"], thresholds=dict(b1=float(t),b3=u),
                     extractor=LOCK["extractor"],status="RESEARCH_ONLY"),target)
    sha = digest(target)
    saved = joblib.load(target)
    assert digest(target) == sha and saved["thresholds"] == dict(b1=t,b3=u)
    np.testing.assert_allclose(probabilities(saved,lex[val],num[val]),prob[2],rtol=0,atol=1e-12)
    config.update(bundle_sha256=sha,thresholds=saved["thresholds"],external_hashes=AUDIT["hashes"])
    log("LOCK",sha,t,u)
    slices = []
    development = parts(saved,lex[val],num[val])
    cuts = dict(combined=float(t),svm=float(choose(y[val],development["svm"],46)),
                trees=float(choose(y[val],development["trees"],46)))
    config.update(component_thresholds=cuts)
    report(slices,"validation",y[val],raw[val],development,cuts)
    report(slices,"pilot",py,pilot_raw,parts(saved,plex,pa),cuts)
    log("CUTS",cuts)
    rows.append(dict(source="validation",model="B1",split_hash=scale_hash,**score(y[val],prob[2],t)))
    p = probabilities(saved,plex,pa)
    mixed = p.copy()
    mixed[full] = q
    for tag, truth, scores, cut in [
            ("B1",py,p,t), ("B3",py[full],q,u), ("fallback",py[~full],p[~full],t),
            ("B3+B1",py,mixed,np.where(full,u,t))]:
        m = score(truth,scores,cut)
        if tag == "B3":
            assert [m[k] for k in ("tp","fp","tn","fn")] == [501,12,920,110]
        rows.append(dict(source="pilot",model=tag,split_hash=phash,**m))
        log("PILOT",tag,m)
    files = {k:verified(k,v) for k,v in AUDIT["hashes"].items()}
    lookup = patches(["outside020","reverse020"])
    for tag in ("rmit","uci"):
        cfg = AUDIT["external"][tag]
        key = tag+"017-keys.npz"
        data = np.load(files[key])
        labels, groups = data["labels"],data["groups"]
        assert set(data["splits"]) == {"external"}
        assert np.bincount(labels).tolist() == [cfg["kept_0"],cfg["kept_1"]]
        assert len(np.unique(groups)) == cfg["groups"]
        text = load_npz(files[tag+"017.npz"])
        num = np.load(files[tag+"017.npy"])
        assert text.shape == (len(labels),2**21) and num.shape == (len(labels),28)
        assert np.isfinite(num).all() and np.isfinite(text.data).all()
        if tag == "uci":
            px,pa,py = matched(text,num,labels)
            assert len(py)==2*(8894+396+1033)
            px,pa = apply_patch(px,pa,lookup,np.ones(len(py),bool))
            assert (px[::2]!=px[1::2]).nnz==0 and np.array_equal(pa[::2],pa[1::2])
            paired = probabilities(saved,px,pa)
            np.testing.assert_allclose(paired[::2],paired[1::2],atol=1e-12,rtol=0)
            config.update(pair_count=len(py)//2,pair_flips=int(((paired[::2]>=t)!=(paired[1::2]>=t)).sum()))
            assert config["pair_flips"]==0
            log("PAIRS",config["pair_count"])
        text,canonical = apply_patch(text,num,lookup,np.ones(len(labels),bool))
        components = parts(saved,text,canonical)
        prob = components["combined"]
        assert np.isfinite(prob).all()
        report(slices,tag,labels,num,components,cuts)
        m = score(labels,prob,t)
        pred = (prob >= t).astype(int)
        if tag == "rmit":
            # With only positives, report detection and misses, not specificity or calibration.
            rng = np.random.default_rng(42)
            _, inv = np.unique(groups,return_inverse=True)
            n = cfg["groups"]
            idx = rng.integers(n,size=(2000,n))
            draws = np.bincount(inv,weights=pred)[idx].sum(1)/np.bincount(inv)[idx].sum(1)
            ci = dict(recall=np.quantile(draws,[.025,.975]).tolist(),fpr=[None,None])
            for k in ("fp","tn","precision","ece","brier","loss"):
                m[k] = None
        else:
            ci = group_ci(labels,{"B1":pred},groups,2000,42)["B1"]
        rows.append(dict(source=tag,purpose="external-diagnostic",model="B1",groups=cfg["groups"],
                         split_hash=AUDIT["hashes"][key],recall_low=ci["recall"][0],recall_high=ci["recall"][1],
                         fpr_low=ci["fpr"][0],fpr_high=ci["fpr"][1],**m))
        print("EXTERNAL",tag,m,ci,flush=True)

    pd.DataFrame(slices).to_csv("strata.csv",index=False)
    pd.DataFrame(rows).assign(**common,b1_threshold=t,b3_threshold=u).to_csv("metrics.csv",index=False)
    config.update(usage())
    Path("hyperparameters.json").write_text(json.dumps(config,indent=2))
    log("DONE")


if __name__ == "__main__":
    with threadpool_limits(1):
        run()
