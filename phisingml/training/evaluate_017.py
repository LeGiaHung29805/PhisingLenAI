"""No fit, threshold selection or final test access. Aggregate diagnostics only."""
import hashlib
import json
from pathlib import Path
import resource
import time

import catboost
import joblib
import numpy as np
import pandas as pd
import sklearn
from scipy.sparse import load_npz, hstack
from scipy.special import expit, logit
from sklearn.metrics import confusion_matrix, f1_score, log_loss
from threadpoolctl import threadpool_limits

from eval.ml.evaluate import group_ci, metrics
from phisingml.training.scale_011 import digest, checked, margins
from phisingml.training.calibrate_016 import score, pilot_validation, b3_score

CFG = None
AUDIT = None


def verified(name, sha):
    path, = Path("/kaggle/input").rglob(name)
    if digest(path) != sha:
        raise ValueError(name)
    return path


def latency(fn):
    for i in range(5):
        fn(i)
    ms = []
    for i in range(100):
        t = time.perf_counter()
        fn(i)
        ms.append(1000*(time.perf_counter()-t))
    return dict(n=len(ms), p50_ms=float(np.median(ms)), p95_ms=float(np.quantile(ms,.95)))


def run():
    global LOCK, PILOT
    start = time.monotonic()
    LOCK, PILOT = CFG["lock"], CFG["pilot"]
    path = verified("research016.joblib",CFG["bundle_sha256"])
    cbm = verified("frozen016.cbm",CFG["b3"]["cbm_sha"])
    files = {k:verified(k,v) for k,v in AUDIT["hashes"].items()}
    assert sklearn.__version__ == CFG["sklearn"] and catboost.__version__ == CFG["catboost"]
    saved = joblib.load(path)
    assert saved["thresholds"] == CFG["thresholds"]["primary"]
    assert saved["b3"] == CFG["b3"] and saved["extractor"] == AUDIT["extractor"]
    t,u = saved["thresholds"]["b1"],saved["thresholds"]["b3"]
    model = catboost.CatBoostClassifier()
    model.load_model(str(cbm))
    details = dict(run="017",device="CPU",seed=42,timeout_s=1800,sklearn=sklearn.__version__,
                   catboost=catboost.__version__,thresholds=saved["thresholds"],bundle_sha256=digest(path),
                   cbm_sha=digest(cbm),hashes=AUDIT["hashes"],extractor=saved["extractor"],
                   evaluation="frozen, no fitting",bootstrap=2000)
    print("LOCK",details,flush=True)

    def predict(text, num):
        z = margins(saved["b1"],text,num)
        return saved["logistic"].predict_proba(z)[:,1]

    rows = []
    y, full, lex, a, abc, split = pilot_validation()
    assert split == CFG["pilot_split"]
    p, q = predict(lex,a), b3_score(model,abc,saved["b3"])
    mixed = p.copy()
    mixed[full] = q
    for tag, truth, prob, cut, expected in [
            ("B1",y,p,t,[490,9,932,123]), ("B3",y[full],q,u,[501,12,920,110]),
            ("fallback",y[~full],p[~full],t,[2,0,9,0]),
            ("B3+B1",y,mixed,np.where(full,u,t),[503,12,929,110])]:
        m = score(truth,prob,cut)
        assert [m[k] for k in ("tp","fp","tn","fn")] == expected
        rows.append(dict(source="pilot",purpose="replay",model=tag,split_hash=split,**m))
        print("REPLAY",tag,m,flush=True)
    details["latency"] = dict(B1=latency(lambda i:predict(lex[i:i+1],a[i:i+1])),
                              B3=latency(lambda i:b3_score(model,abc[i:i+1],saved["b3"])))
    sample = catboost.Pool(abc[:100])
    shap = model.get_feature_importance(sample,type="ShapValues",thread_count=2)
    raw = model.predict(sample,prediction_type="RawFormulaVal")
    err = float(np.max(np.abs(shap.sum(axis=1)-raw)))
    assert shap.shape == (100,63) and err < .001
    details["shap"] = dict(n=100,max_error=err)
    print("DIAGNOSTICS",details["latency"],details["shap"],flush=True)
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
        prob = np.concatenate([predict(text[i:i+4096],num[i:i+4096]) for i in range(0,len(labels),4096)])
        assert np.isfinite(prob).all()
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
    details.update(seconds=time.monotonic()-start,cpu_seconds=time.process_time(),
                   peak_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
    pd.DataFrame(rows).assign(run="017",device="CPU",seed=42,b1_threshold=t,b3_threshold=u).to_csv("metrics.csv",index=False)
    Path("audit.json").write_text(json.dumps(details,indent=2))
    print("DONE",details["seconds"],flush=True)


if __name__ == "__main__":
    with threadpool_limits(1):
        run()
