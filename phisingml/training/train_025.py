"""B1 feature ablation and B3 replay. No independent confirmation or test labels."""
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
from phisingml.training.scale_011 import digest, checked, load_inputs
from phisingml.training.b1_025 import widths, margins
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





from phisingml.training.train_023 import negative_cut, prepare
from phisingml.training.b1_024 import extend

LEXICAL_SHA = None
FEATURE_SHA = None


def compare_folds(text,a,y,g):
    rows = []
    seen = np.zeros(len(y),int)
    for fold,(fit,held) in enumerate(GroupKFold(n_splits=3).split(a,y,g)):
        assert not np.intersect1d(g[fit],g[held]).size
        seen[held] += 1
        w = trial_weights("B",y[fit],a[fit,:28])
        truth = y[held]==1
        host = a[held,1]
        for width in (28,36):
            keep,tf,scaler,x = prepare(text[fit],a[fit,:width])
            linear = LinearSVC(**CFG["svm"]).fit(x,y[fit],sample_weight=w)
            assert linear.n_iter_ < linear.max_iter
            trees = ExtraTreesClassifier(**CFG["forest"]).fit(a[fit,:width],y[fit],sample_weight=w)
            z = margins((keep,tf,scaler,linear,trees),text[held],a[held,:width])
            cuts = np.array([negative_cut(c) for c in z[~truth].T])
            alert = z>=cuts
            assert (alert[~truth].sum(axis=0)<=sum(~truth)*18//1000).all()
            if width==28:
                original = alert
            for j,name in enumerate(("svm","trees")):
                pred,old = alert[:,j],original[:,j]
                for level,m in (("all",host>0),("small",host<=12),("medium",(host>12)&(host<=20)),("large",host>20)):
                    tn,fp,fn,tp = confusion_matrix(truth[m],pred[m],labels=[False,True]).ravel()
                    rows.append(dict(fold=fold,component=name,width=width,host=level,threshold=cuts[j],
                                     n=m.sum(),groups=len(np.unique(g[held][m])),tp=tp,fp=fp,tn=tn,fn=fn,
                                     rescued=(m&truth&pred&~old).sum(),lost=(m&truth&old&~pred).sum(),
                                     svm_iter=linear.n_iter_,**usage()))
            log("FOLD",fold,width,rows[-4])
    assert (seen==1).all()
    pd.DataFrame(rows).to_csv("folds.csv",index=False)


def curves(history):
    import matplotlib.pyplot as plt
    fig,axes = plt.subplots(1,3,figsize=(13,4),layout="constrained")
    for ax,key in zip(axes,("recall","fpr","loss")):
        for trial in ("LS","LT"):
            rows = [r for r in history if r["split"]=="validation" and r["trial"]==trial]
            ax.plot([r["trees"] for r in rows],[r[key] for r in rows],marker="o",label=trial)
        ax.set(title=key,xlabel="Trees",xticks=[64,200,400])
        ax.legend()
    fig.suptitle("B1 025 | validation | up to 61 false positives")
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
    config = dict(run="025",device="CPU",seed=42,timeout_s=1800,sklearn=sklearn.__version__,
                  catboost=catboost.__version__,numpy=np.__version__,lock=LOCK,normalization=ROOT,
                  pilot=PILOT,pilot_split=phash,b3=CFG["b3"],baseline_sha=CFG["bundle_sha256"],
                  baseline_threshold=oldcuts["combined"],svm=CFG["svm"],forest=CFG["forest"],
                  fusion=CFG["trials"]["interaction"],tfidf=TfidfTransformer(sublinear_tf=True).get_params(),
                  min_df=2,numeric_scale=.12,folds=3,negative_limit=.018,trials={})
    log("CONFIG",config)
    smoke = np.r_[tr[y[tr]==0][:32],tr[y[tr]==1][:32]]
    probe = ExtraTreesClassifier(n_estimators=2,random_state=42).fit(num[smoke],y[smoke])
    assert np.isfinite(probe.predict_proba(num[smoke])).all()
    config.update(features_sha=FEATURE_SHA,lexical_sha=LEXICAL_SHA)
    active = np.concatenate([tr,cal,val])
    features = np.zeros((len(num),36),dtype=np.float32)
    features[active] = extend(lex[active],num[active],"L")
    compare_folds(lex[tr],features[tr],y[tr],groups[tr])

    common = dict(run="025",seed=42,device="CPU",revision=LOCK["revision"])
    scale_hash = LOCK["hashes"]["split011.npz"]
    history,rows = [],[]
    best = None
    for trial in ("LS","LT"):
        w = trial_weights("B",y[tr],num[tr])
        sw,tw = widths(trial)
        keep,tf,scaler,x = prepare(lex[tr],features[tr,:sw])
        linear = LinearSVC(**CFG["svm"])
        trees = ExtraTreesClassifier(**CFG["forest"])
        config["trials"][trial] = dict(svm_width=sw,tree_width=tw,nonroot_positive_factor=3,maximum=float(w.max()))
        log("TRIAL",trial,config["trials"][trial])
        linear.fit(x,y[tr],sample_weight=w)
        assert linear.n_iter_ < linear.max_iter
        for step in (64,200,400):
            trees.set_params(n_estimators=step).fit(features[tr,:tw],y[tr],sample_weight=w)
            bundle = (keep,tf,scaler,linear,trees)
            zcal = margins(bundle,lex[cal],features[cal])
            logistic = clone(baseline).fit(zcal,y[cal])
            assert logistic[-1].n_iter_[0] < logistic[-1].max_iter
            prob = [logistic.predict_proba(margins(bundle,lex[ix],features[ix]))[:,1] for ix in (tr,cal,val)]
            t = float(choose(y[val],prob[2],61))
            for name,ix,p in zip(("train","calibration","validation"),(tr,cal,val),prob):
                row = dict(**common,trial=trial,model="B1",split=name,split_hash=scale_hash,trees=step,
                           svm_iter=int(linear.n_iter_),logistic_iter=int(logistic[-1].n_iter_[0]),
                           **score(y[ix],p,t),**usage())
                history.append(row)
                log("STEP",row)
        j = 1 if trial=="LS" else 0
        check = margins(bundle,lex[val],features[val])[:,j]
        np.testing.assert_allclose(check,z[:,j],rtol=0,atol=1e-10)
        config["trials"][trial]["unchanged_max_error"] = float(np.max(abs(check-z[:,j])))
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
    trial = best["trial"]
    pa = extend(plex,pa,"L")
    target = Path("research025.joblib")
    joblib.dump(dict(trial=trial,lexical_sha=LEXICAL_SHA,features_sha=FEATURE_SHA,policy=ROOT["policy"],policy_sha=ROOT["policy_sha"],b1=bundle, logistic=logistic, b3=CFG["b3"], thresholds=dict(b1=float(t),b3=u),
                     extractor=LOCK["extractor"],status="RESEARCH_ONLY"),target)
    sha = digest(target)
    saved = joblib.load(target)
    assert digest(target) == sha and saved["thresholds"] == dict(b1=t,b3=u)
    np.testing.assert_allclose(probabilities(saved,lex[val],features[val]),expected,rtol=0,atol=1e-12)
    config.update(bundle_sha256=sha,thresholds=saved["thresholds"],external_hashes=AUDIT["hashes"])
    log("LOCK",sha,t,u)
    slices = []
    development = parts(saved,lex[val],features[val])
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
    diagnose(errors,"validation","025",y[val],raw[val],groups[val],development,cuts)
    config["validation_ci"] = group_ci(y[val],{"022":old_val.astype(int),"025":new.astype(int)},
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
            paired = probabilities(saved,px,extend(px,pa,"L"))
            np.testing.assert_allclose(paired[::2],paired[1::2],atol=1e-12,rtol=0)
            config.update(pair_count=len(py)//2,pair_flips=int(((paired[::2]>=t)!=(paired[1::2]>=t)).sum()))
            assert config["pair_flips"]==0
            log("PAIRS",config["pair_count"])
        text,canonical = apply_patch(text,num,lookup,np.ones(len(labels),bool))
        components = parts(saved,text,extend(text,canonical,"L"))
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
