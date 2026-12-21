"""B1 fusion calibration and B3 replay. No independent confirmation or test labels."""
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
from sklearn.pipeline import make_pipeline, make_union
from sklearn.preprocessing import PolynomialFeatures, SplineTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, log_loss
from sklearn.preprocessing import StandardScaler
from phisingml.training.train_021 import rank, diagnose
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




def candidates():
    def spline(n):
        return SplineTransformer(n_knots=n,degree=2,knots="uniform",include_bias=False)

    def stack(c,*transforms):
        return make_pipeline(*transforms,LogisticRegression(C=c,solver="lbfgs",max_iter=2000,random_state=42))

    for c in (.1,10):
        yield "linear_"+str(c),stack(c,StandardScaler())
    for degree in (2,3):
        yield "poly_"+str(degree),stack(1,PolynomialFeatures(degree,include_bias=False),StandardScaler())
    for n in (5,9):
        yield "spline_"+str(n),stack(10,spline(n))
    yield "interaction",stack(10,make_union(spline(5),PolynomialFeatures(2,interaction_only=True,include_bias=False)))


def disagreements(rows,source,truth,groups,a,z,old,new,cuts):
    left = z[:,0] >= cuts["svm"]
    right = z[:,1] >= cuts["trees"]
    for name,mask in [("both",left & right),("svm",left & ~right),
                      ("trees",~left & right),("neither",~left & ~right)]:
        pos = mask & (truth==1)
        neg = mask & (truth==0)
        rows.append(dict(source=source,signal=name,n=int(mask.sum()),groups=len(np.unique(groups[mask])),
                         positive=int(pos.sum()),negative=int(neg.sum()),fn021=int((pos & ~old).sum()),
                         https_fn021=int((pos & ~old & (a[:,21]==1)).sum()),
                         recovered=int((pos & ~old & new).sum()),lost=int((pos & old & ~new).sum()),
                         fp021=int((neg & old).sum()),fp022=int((neg & new).sum()),
                         fn022=int((pos & ~new).sum())))


def compare(y_cal,z_cal,y_val,z_val,baseline):
    rows, fits = [], {}
    best = None
    for trial,model in [("baseline",baseline),*candidates()]:
        start = time.monotonic()
        if trial != "baseline":
            model.fit(z_cal,y_cal)
            lr = model[-1]
        else:
            lr = baseline
        assert lr.n_iter_[0] < lr.max_iter
        fits[trial] = dict(model=str(model),params=lr.get_params(),iterations=int(lr.n_iter_[0]),
                           fit=trial!="baseline",seconds=time.monotonic()-start)
        log("MODEL",trial,fits[trial])
        p = model.predict_proba(z_val)[:,1]
        assert np.isfinite(p).all()
        for budget in (55,61):
            threshold = float(choose(y_val,p,budget))
            for split,y,prob in [("calibration",y_cal,model.predict_proba(z_cal)[:,1]),("validation",y_val,p)]:
                row = dict(trial=trial,split=split,budget=budget,**score(y,prob,threshold))
                rows.append(row)
                log("METRIC",row)
            assert row["fp"] <= budget and row["fp"]*50 < row["fp"]+row["tn"]
            if trial=="baseline":
                assert (row["tp"],row["fp"]) == {55:(799,54),61:(802,61)}[budget]
            if budget==61 and (best is None or rank(row)<rank(best)):
                best = row
                winner = model,threshold,p
    pd.DataFrame(rows).to_csv("comparison.csv",index=False)
    return best,winner,fits


def run():
    global LOCK, PILOT
    LOCK, PILOT = CFG["lock"], CFG["pilot"]
    path = verified("research021.joblib", CFG["bundle_sha256"])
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
    z = {tag:margins(bundle,lex[ix],num[ix]) for tag,ix in
         (("train",tr),("calibration",cal),("validation",val))}
    original = saved["logistic"]
    old = score(py,probabilities(saved,plex,pa),saved["thresholds"]["b1"])
    assert (old["tp"],old["fp"])==(493,13)
    old_val = original.predict_proba(z["validation"])[:,1] >= saved["thresholds"]["b1"]
    assert counts(y[val],old_val)["tp"]==799 and counts(y[val],old_val)["fp"]==54
    assert np.all(num[val][(y[val]==1)&~old_val,21]==1)
    log("REPLAY",old)
    best,(logistic,t,expected),fits = compare(y[cal],z["calibration"],y[val],z["validation"],original)
    log("LOCKED",best)
    config = dict(run="022",device="CPU",seed=42,timeout_s=1800,sklearn=sklearn.__version__,
                  catboost=catboost.__version__,numpy=np.__version__,lock=LOCK,normalization=ROOT,
                  pilot=PILOT,pilot_split=phash,b3=CFG["b3"],base_sha=CFG["bundle_sha256"],
                  svm=CFG["svm"],forest=CFG["forest"],trials=fits,selected=best["trial"],budget=61)
    common = dict(run="022",seed=42,device="CPU",revision=LOCK["revision"])
    scale_hash = LOCK["hashes"]["split011.npz"]
    rows = []
    target = Path("research022.joblib")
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
    cuts = dict(CFG["component_thresholds"],combined=t)
    config["component_thresholds"] = cuts
    errors,delta = [],[]
    for tag,ix in (("train",tr),("calibration",cal),("validation",val)):
        decisions = []
        for version,fuser,thresholds in [("021",original,CFG["component_thresholds"]),("022",logistic,cuts)]:
            values = dict(svm=z[tag][:,0],trees=z[tag][:,1],combined=fuser.predict_proba(z[tag])[:,1])
            diagnose(errors,tag,version,y[ix],raw[ix],groups[ix],values,thresholds)
            decisions.append(values["combined"]>=thresholds["combined"])
        disagreements(delta,tag,y[ix],groups[ix],raw[ix],z[tag],*decisions,cuts)
    pd.DataFrame(delta).to_csv("disagreements.csv",index=False)
    config["validation_ci"] = group_ci(y[val],{"021":old_val.astype(int),"022":(expected>=t).astype(int)},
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
