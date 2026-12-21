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
from phisingml.training.b1_026 import weighted, margins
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

CHANNELS = None
FEATURE_SHA = None
from phisingml.training.train_026 import mapping, remap, fit_linear
from phisingml.training.b1_027 import triple, combine, fusion_parts

SECOND = None
TRIALS = ("AVG","MIX","TRI","GAP")


def disagreement(fold,z,y,g):
    truth = y==1
    cuts = np.array([negative_cut(c) for c in z[~truth].T])
    alert = z>=cuts
    assert (alert[~truth].sum(axis=0)<=sum(~truth)*18//1000).all()
    codes = alert @ np.array([4,2,1])
    rows = []
    for code in range(8):
        m = codes==code
        rows.append(dict(fold=fold,pattern=format(code,"03b"),n=int(m.sum()),
                         positive=int((truth&m).sum()),negative=int((~truth&m).sum()),
                         groups=len(np.unique(g[m])),svm022_cut=cuts[0],svm026_cut=cuts[1],tree_cut=cuts[2]))
    return rows


def compare_folds(old,new,a,y,g):
    rows = []
    seen = np.zeros(len(y),int)
    for fold,(fit,held) in enumerate(GroupKFold(n_splits=3).split(a,y,g)):
        assert not np.intersect1d(g[fit],g[held]).size
        seen[held] += 1
        w = trial_weights("B",y[fit],a[fit])
        trees = ExtraTreesClassifier(**CFG["forest"]).fit(a[fit],y[fit],sample_weight=w)
        models = (fit_linear(old[fit],a[fit],y[fit],w,trees,"022"),
                  fit_linear(new[fit],a[fit],y[fit],w,trees,"P"))
        z = triple(models,(old[held],new[held]),a[held])
        current = disagreement(fold,z,y[held],g[held])
        rows.extend(current)
        log("FOLD",fold,"P only",current[2],"022 only",current[4])
    assert (seen==1).all()
    def total(pattern):
        return sum(r["positive"] for r in rows if r["pattern"]==pattern)
    assert (total("000"),total("010"),total("100"))==(2436,326,397)
    pd.DataFrame(rows).to_csv("folds.csv",index=False)


def curves(history):
    import matplotlib.pyplot as plt
    fig,axes = plt.subplots(1,3,figsize=(12,4),layout="constrained")
    for ax,key in zip(axes,("recall","fpr","loss")):
        rows = [r for r in history if r["split"]=="validation"]
        bars = ax.bar([r["trial"] for r in rows],[r[key] for r in rows])
        ax.bar_label(bars,fmt="%.5f")
        ax.set(title=key,ylim=(0,max(r[key] for r in rows)*1.2))
    fig.suptitle("B1 027 | validation | frozen ExtraTrees 022")
    fig.savefig("comparison.png",dpi=140)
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
    config = dict(run="027",device="CPU",seed=42,timeout_s=1800,sklearn=sklearn.__version__,
                  catboost=catboost.__version__,numpy=np.__version__,lock=LOCK,normalization=ROOT,
                  pilot=PILOT,pilot_split=phash,b3=CFG["b3"],baseline_sha=CFG["bundle_sha256"],
                  baseline_threshold=oldcuts["combined"],svm=CFG["svm"],forest=CFG["forest"],
                  fusion=CFG["trials"]["interaction"],tfidf=TfidfTransformer(sublinear_tf=True).get_params(),
                  min_df=2,numeric_scale=.12,folds=3,negative_limit=.018,trials={})
    log("CONFIG",config)
    smoke = np.r_[tr[y[tr]==0][:32],tr[y[tr]==1][:32]]
    probe = ExtraTreesClassifier(n_estimators=2,random_state=42).fit(num[smoke],y[smoke])
    assert np.isfinite(probe.predict_proba(num[smoke])).all()
    config.update(features_sha=FEATURE_SHA,channels=CHANNELS)
    lookup026 = mapping()
    active = np.concatenate([tr,cal,val])
    mapped = remap(lookup026,lex[active],num[active])
    indices = np.zeros(len(num),int)
    indices[active] = np.arange(len(active))
    compare_folds(lex[tr],mapped[indices[tr]],num[tr],y[tr],groups[tr])
    second = joblib.load(verified("research026.joblib",SECOND["bundle_sha256"]))
    assert second["trial"]==second["b1"][5]=="P"
    assert second["features_sha"]==SECOND["features_sha"]
    assert second["thresholds"]==SECOND["thresholds"]
    assert second["policy_sha"]==ROOT["policy_sha"] and second["extractor"]==LOCK["extractor"]
    models = (saved["b1"],second["b1"])
    assert len(models[0][4].estimators_)==400
    scores = [triple(models,(lex[ix],mapped[indices[ix]]),num[ix]) for ix in (tr,cal,val)]
    np.testing.assert_allclose(scores[2][:,[0,2]],z,rtol=0,atol=1e-10)
    replay = score(y[val],second["logistic"].predict_proba(scores[2][:,1:])[:,1],second["thresholds"]["b1"])
    assert (replay["tp"],replay["fp"])==(800,61)
    log("REPLAY 026",replay)
    config.update(second_sha=SECOND["bundle_sha256"],channel_sha=SECOND["features_sha"],replay026=replay)
    common = dict(run="027",seed=42,device="CPU",revision=LOCK["revision"])
    scale_hash = LOCK["hashes"]["split011.npz"]
    history,rows = [],[]
    best = None
    for trial in TRIALS:
        inputs = [combine(trial,v) for v in scores]
        logistic = clone(baseline).fit(inputs[1],y[cal])
        assert logistic[-1].n_iter_[0] < logistic[-1].max_iter
        config["trials"][trial] = dict(width=inputs[1].shape[1],logistic_iter=int(logistic[-1].n_iter_[0]))
        log("TRIAL",trial,config["trials"][trial])
        prob = [logistic.predict_proba(v)[:,1] for v in inputs]
        t = float(choose(y[val],prob[2],61))
        for name,ix,p in zip(("train","calibration","validation"),(tr,cal,val),prob):
            row = dict(**common,trial=trial,model="B1",split=name,split_hash=scale_hash,trees=400,
                       svm022_iter=int(models[0][3].n_iter_),svm026_iter=int(models[1][3].n_iter_),logistic_iter=int(logistic[-1].n_iter_[0]),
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
            winner = (models,logistic,t,prob[2])
    bundle,logistic,t,expected = winner
    config.update(selected=best["trial"],budget=61)
    log("WINNER",best)
    curves(history)
    pd.DataFrame(history).to_csv("history.csv",index=False)
    pd.DataFrame(budgets).to_csv("budgets.csv",index=False)
    trial = best["trial"]

    target = Path("research027.joblib")
    joblib.dump(dict(trial=trial,channel_sha=SECOND["features_sha"],features_sha=FEATURE_SHA,policy=ROOT["policy"],policy_sha=ROOT["policy_sha"],b1=bundle, logistic=logistic, b3=CFG["b3"], thresholds=dict(b1=float(t),b3=u),
                     extractor=LOCK["extractor"],status="RESEARCH_ONLY"),target)
    sha = digest(target)
    saved = joblib.load(target)
    assert digest(target) == sha and saved["thresholds"] == dict(b1=t,b3=u)
    np.testing.assert_allclose(fusion_parts(saved,(lex[val],mapped[indices[val]]),num[val])["combined"],expected,rtol=0,atol=1e-12)
    config.update(bundle_sha256=sha,thresholds=saved["thresholds"],external_hashes=AUDIT["hashes"])
    log("LOCK",sha,t,u)
    slices = []
    development = fusion_parts(saved,(lex[val],mapped[indices[val]]),num[val])
    cuts = dict(combined=t,svm026=float(choose(y[val],development["svm026"],55)),svm=float(choose(y[val],development["svm"],55)),
                trees=float(choose(y[val],development["trees"],55)))
    config["component_thresholds"] = cuts
    new = expected>=t
    config["validation_delta"] = dict(old_joint=int(both.sum()),joint_recovered=int((both&new).sum()),
        other_recovered=int((missed&~both&new).sum()),lost=int(((y[val]==1)&old_val&~new).sum()),
        added_fp=int(((y[val]==0)&~old_val&new).sum()),removed_fp=int(((y[val]==0)&old_val&~new).sum()))
    errors = []
    diagnose(errors,"validation","022",y[val],raw[val],groups[val],
             dict(combined=original,svm=z[:,0],trees=z[:,1]),oldcuts)
    diagnose(errors,"validation","027",y[val],raw[val],groups[val],development,cuts)
    config["validation_ci"] = group_ci(y[val],{"022":old_val.astype(int),"027":new.astype(int)},
                                       groups[val],2000,42)
    pd.DataFrame(errors).to_csv("errors.csv",index=False)
    report(slices,"validation",y[val],raw[val],development,cuts)
    pilot_parts = fusion_parts(saved,(plex,remap(lookup026,plex,pa)),pa)
    report(slices,"pilot",py,pilot_raw,pilot_parts,cuts)
    log("CUTS",cuts)
    rows.append(dict(source="validation",model="B1",split_hash=scale_hash,**score(y[val],expected,t)))
    p = pilot_parts["combined"]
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
            paired = fusion_parts(saved,(px,remap(lookup026,px,pa)),pa)["combined"]
            np.testing.assert_allclose(paired[::2],paired[1::2],atol=1e-12,rtol=0)
            config.update(pair_count=len(py)//2,pair_flips=int(((paired[::2]>=t)!=(paired[1::2]>=t)).sum()))
            assert config["pair_flips"]==0
            log("PAIRS",config["pair_count"])
        text,canonical = apply_patch(text,num,lookup,np.ones(len(labels),bool))
        components = fusion_parts(saved,(text,remap(lookup026,text,canonical)),canonical)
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
