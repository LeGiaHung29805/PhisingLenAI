"""B1 grouped hard-positive mining and B3 replay. No independent confirmation or test labels."""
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
from phisingml.training.train_021 import rank, diagnose, trial_weights
from threadpoolctl import threadpool_limits

from eval.ml.evaluate import group_ci, metrics
from phisingml.training.scale_011 import digest, checked, load_inputs, margins
from phisingml.training.kaggle_005 import choose

from phisingml.training.calibrate_016 import cap, score, pilot_validation, b3_score, plot
from phisingml.training.evaluate_017 import verified

from phisingml.datasets.patch_020 import fingerprints
from phisingml.training.diagnose_019 import matched, fingerprint, counts

from phisingml.training.train_020 import patches, apply_patch, report, parts, probabilities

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





def negative_cut(scores):
    if not len(scores) or not np.isfinite(scores).all():
        raise ValueError("Invalid negative scores")
    budget = len(scores)*18//1000
    return float(np.nextafter(np.sort(scores)[::-1][budget],np.inf))


def prepare(text,a):
    keep = np.asarray((text>0).sum(axis=0)).ravel()>=2
    tf = TfidfTransformer(sublinear_tf=True)
    scaler = StandardScaler().fit(a)
    x = hstack([tf.fit_transform(text[:,keep]),np.clip(scaler.transform(a),-5,5)*.12],format="csr")
    return keep,tf,scaler,x


def mine(text,a,y,g,raw):
    seen = np.zeros(len(y),int)
    alert = np.zeros((len(y),2),bool)
    folds = []
    for k,(fit,held) in enumerate(GroupKFold(n_splits=3).split(a,y,g)):
        assert not np.intersect1d(g[fit],g[held]).size
        assert set(y[fit])==set(y[held])=={0,1}
        keep,tf,scaler,x = prepare(text[fit],a[fit])
        w = trial_weights("B",y[fit],a[fit])
        linear = LinearSVC(**CFG["svm"]).fit(x,y[fit],sample_weight=w)
        assert linear.n_iter_ < linear.max_iter
        trees = ExtraTreesClassifier(**CFG["forest"]).fit(a[fit],y[fit],sample_weight=w)
        scores = margins((keep,tf,scaler,linear,trees),text[held],a[held])
        assert np.isfinite(scores).all()
        neg = y[held]==0
        cuts = [negative_cut(c) for c in scores[neg].T]
        alert[held] = scores>=cuts
        seen[held] += 1
        fp = alert[held][neg].sum(axis=0)
        assert (fp <= neg.sum()*18//1000).all()
        folds.append(dict(fold=k,n=len(held),fit=len(fit),groups=len(np.unique(g[held])),
                          negatives=int(neg.sum()),svm_iter=int(linear.n_iter_),svm_cut=cuts[0],
                          trees_cut=cuts[1],svm_fp=int(fp[0]),trees_fp=int(fp[1]),
                          hard=int(((y[held]==1)&~alert[held].any(axis=1)).sum()),**usage()))
        log("FOLD",folds[-1])
    assert (seen==1).all()
    hard = (y==1)&~alert.any(axis=1)
    false = (y==0)&alert.any(axis=1)
    assert hard.any() and false.any()
    summary = []
    diagnose(summary,"train","oof",y,raw,g,dict(either=alert.any(axis=1)),dict(either=.5))
    for axis,levels in [("path",np.select([raw[:,3]==0,(raw[:,3]==1)&(raw[:,5]==1)],["empty","slash"],"other")),
                        ("https",raw[:,21]),("host",np.select([raw[:,1]<=12,raw[:,1]<=20],["small","medium"],"large")),
                        ("total",np.ones(len(y)))]:
        for level in np.unique(levels):
            row, = [v for v in summary if v["axis"]==axis and v["level"]==level]
            row["hard_groups"] = len(np.unique(g[hard & (levels==level)]))
    pd.DataFrame(folds).to_csv("folds.csv",index=False)
    pd.DataFrame(summary).to_csv("mining.csv",index=False)
    return hard,false


def weights(name,y,a,hard,false):
    if name not in ("H2","H4","H2N") or np.any(hard & (y!=1)) or np.any(false & (y!=0)):
        raise ValueError("Bad hard-example mask")
    w = trial_weights("B",y,a)
    w[hard] *= 4 if name=="H4" else 2
    if name=="H2N":
        w[false] *= 2
    return w/w.mean()


def curves(history):
    import matplotlib.pyplot as plt
    fig,axes = plt.subplots(1,3,figsize=(13,4),layout="constrained")
    for ax,key in zip(axes,("recall","fpr","loss")):
        for trial in ("H2","H4","H2N"):
            rows = [r for r in history if r["split"]=="validation" and r["trial"]==trial]
            ax.plot([r["trees"] for r in rows],[r[key] for r in rows],marker="o",label=trial)
        ax.set(title=key,xlabel="Trees",xticks=[64,200,400])
        ax.legend()
    fig.suptitle("B1 023 | validation | up to 61 false positives")
    fig.savefig("learning_curve.png",dpi=140)
    plt.close(fig)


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
    bundle = saved["b1"]
    assert CFG["selected"]=="interaction"
    previous = joblib.load(verified("research021.joblib",CFG["base_sha"]))
    z = margins(bundle,lex[val],num[val])
    baseline = saved["logistic"]
    original = baseline.predict_proba(z)[:,1]
    old_val = original>=saved["thresholds"]["b1"]
    old = score(py,probabilities(saved,plex,pa),saved["thresholds"]["b1"])
    assert (old["tp"],old["fp"])==(498,15)
    oldcuts = CFG["component_thresholds"]
    missed = (y[val]==1)&~old_val
    both = missed & (z[:,0]<oldcuts["svm"]) & (z[:,1]<oldcuts["trees"])
    assert both.sum()==97 and missed.sum()==108
    budgets = []
    for name,pred,expected_counts in [
            ("021",probabilities(previous,lex[val],num[val]),(802,61)),("022",original,(802,60))]:
        for budget in (55,61):
            threshold = choose(y[val],pred,budget)
            rec = dict(trial=name,budget=budget,**score(y[val],pred,threshold))
            if budget==61:
                assert (rec["tp"],rec["fp"])==expected_counts
            budgets.append(rec)
            log("REPLAY",rec)
    assert np.array_equal(old_val,original>=budgets[-1]["threshold"])
    del previous
    config = dict(run="023",device="CPU",seed=42,timeout_s=1800,sklearn=sklearn.__version__,
                  catboost=catboost.__version__,numpy=np.__version__,lock=LOCK,normalization=ROOT,
                  pilot=PILOT,pilot_split=phash,b3=CFG["b3"],baseline_sha=CFG["bundle_sha256"],
                  baseline_threshold=oldcuts["combined"],svm=CFG["svm"],forest=CFG["forest"],
                  fusion=CFG["trials"]["interaction"],tfidf=TfidfTransformer(sublinear_tf=True).get_params(),
                  min_df=2,numeric_scale=.12,folds=3,negative_limit=.018,trials={})
    log("CONFIG",config)
    smoke = np.r_[tr[y[tr]==0][:32],tr[y[tr]==1][:32]]
    probe = ExtraTreesClassifier(n_estimators=2,random_state=42).fit(num[smoke],y[smoke])
    assert np.isfinite(probe.predict_proba(num[smoke])).all()
    hard,false = mine(lex[tr],num[tr],y[tr],groups[tr],raw[tr])
    config.update(hard_positives=int(hard.sum()),hard_negatives=int(false.sum()))
    keep,tf,scaler,x = prepare(lex[tr],num[tr])
    common = dict(run="023",seed=42,device="CPU",revision=LOCK["revision"])
    scale_hash = LOCK["hashes"]["split011.npz"]
    history,rows = [],[]
    best = None
    for trial in ("H2","H4","H2N"):
        w = weights(trial,y[tr],num[tr],hard,false)
        linear = LinearSVC(**CFG["svm"])
        trees = ExtraTreesClassifier(**CFG["forest"])
        config["trials"][trial] = dict(hard_positive_factor=4 if trial=="H4" else 2,
                                       hard_negative_factor=2 if trial=="H2N" else 1,
                                       nonroot_positive_factor=3,maximum=float(w.max()))
        log("TRIAL",trial,config["trials"][trial])
        linear.fit(x,y[tr],sample_weight=w)
        assert linear.n_iter_ < linear.max_iter
        for step in (64,200,400):
            trees.set_params(n_estimators=step).fit(num[tr],y[tr],sample_weight=w)
            bundle = (keep,tf,scaler,linear,trees)
            zcal = margins(bundle,lex[cal],num[cal])
            logistic = clone(baseline).fit(zcal,y[cal])
            assert logistic[-1].n_iter_[0] < logistic[-1].max_iter
            prob = [logistic.predict_proba(margins(bundle,lex[ix],num[ix]))[:,1] for ix in (tr,cal,val)]
            t = float(choose(y[val],prob[2],61))
            for name,ix,p in zip(("train","calibration","validation"),(tr,cal,val),prob):
                row = dict(**common,trial=trial,model="B1",split=name,split_hash=scale_hash,trees=step,
                           svm_iter=int(linear.n_iter_),logistic_iter=int(logistic[-1].n_iter_[0]),
                           **score(y[ix],p,t),**usage())
                history.append(row)
                log("STEP",row)
        for budget in (55,61):
            threshold = float(choose(y[val],prob[2],budget))
            result = dict(trial=trial,budget=budget,**score(y[val],prob[2],threshold))
            assert result["fp"]<=budget
            budgets.append(result)
            log("BUDGET",result)
        candidate = history[-1]
        if best is None or rank(candidate)<rank(best):
            best = candidate
            winner = (bundle,logistic,t,prob[2])
    bundle,logistic,t,expected = winner
    config.update(selected=best["trial"],svm=bundle[3].get_params(),budget=61)
    log("WINNER",best)
    curves(history)
    pd.DataFrame(history).to_csv("history.csv",index=False)
    pd.DataFrame(budgets).to_csv("budgets.csv",index=False)
    target = Path("research023.joblib")
    joblib.dump(dict(policy=ROOT["policy"],policy_sha=ROOT["policy_sha"],b1=bundle, logistic=logistic, b3=CFG["b3"], thresholds=dict(b1=float(t),b3=u),
                     extractor=LOCK["extractor"],status="RESEARCH_ONLY"),target)
    sha = digest(target)
    saved = joblib.load(target)
    assert digest(target) == sha and saved["thresholds"] == dict(b1=t,b3=u)
    np.testing.assert_allclose(probabilities(saved,lex[val],num[val]),expected,rtol=0,atol=1e-12)
    config.update(bundle_sha256=sha,thresholds=saved["thresholds"],external_hashes=AUDIT["hashes"])
    log("LOCK",sha,t,u)
    slices = []
    development = parts(saved,lex[val],num[val])
    cuts = dict(combined=t,svm=float(choose(y[val],development["svm"],55)),
                trees=float(choose(y[val],development["trees"],55)))
    config["component_thresholds"] = cuts
    new = expected>=t
    config["validation_delta"] = dict(old_joint=int(both.sum()),joint_recovered=int((both&new).sum()),
        other_recovered=int((missed&~both&new).sum()),lost=int(((y[val]==1)&old_val&~new).sum()),
        added_fp=int(((y[val]==0)&~old_val&new).sum()),removed_fp=int(((y[val]==0)&old_val&~new).sum()))
    errors = []
    diagnose(errors,"validation","022",y[val],raw[val],groups[val],
             dict(combined=original,svm=z[:,0],trees=z[:,1]),oldcuts)
    diagnose(errors,"validation","023",y[val],raw[val],groups[val],development,cuts)
    config["validation_ci"] = group_ci(y[val],{"022":old_val.astype(int),"023":new.astype(int)},
                                       groups[val],2000,42)
    pd.DataFrame(errors).to_csv("errors.csv",index=False)
    report(slices,"validation",y[val],raw[val],development,cuts)
    report(slices,"pilot",py,pilot_raw,parts(saved,plex,pa),cuts)
    log("CUTS",cuts)
    rows.append(dict(source="validation",model="B1",split_hash=scale_hash,**score(y[val],expected,t)))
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
