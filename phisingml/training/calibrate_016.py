"""Fixed B1 refit and B3 replay. No independent confirmation or test labels."""
import base64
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

from eval.ml.evaluate import metrics
from phisingml.training.scale_011 import digest, checked, load_inputs, margins
from phisingml.training.kaggle_005 import choose

LOCK = None
PILOT = None
B3 = None
CBM = None
START = time.monotonic()


def usage():
    import resource
    return dict(seconds=time.monotonic()-START, cpu_seconds=time.process_time(),
                peak_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)


def log(*args):
    print(*args, usage(), flush=True)


def cap(y, mode):
    n = int((y == 0).sum())
    if mode == "primary":
        return (3*n-1)//200
    if mode == "reference":
        return n//100
    raise ValueError(mode)


def route(y, full, p, q, t, mode):
    fallback_fp = int(((y == 0) & ~full & (p >= t)).sum())
    budget = min(cap(y, mode)-fallback_fp, cap(y[full], mode))
    if budget < 0:
        raise ValueError("Fallback exceeds budget")
    u = float(choose(y[full], q, budget))
    mixed = p.copy()
    mixed[full] = q
    return u, mixed, np.where(full, u, t)


def score(y, p, threshold):
    if np.ndim(threshold) == 0:
        m = metrics(y, p, threshold)
    else:
        m = metrics(y, p, .5)
        pred = p >= threshold
        tn, fp, fn, tp = map(int, confusion_matrix(y, pred, labels=[0,1]).ravel())
        m.update(tp=tp, fp=fp, fn=fn, tn=tn, threshold=None,
                 precision=tp/(tp+fp) if tp+fp else None, recall=tp/(tp+fn),
                 fpr=fp/(tn+fp), macro_f1=f1_score(y, pred, average="macro"))
    return dict(**m, loss=log_loss(y,p,labels=[0,1]))


def pilot_validation():
    path, = Path("/kaggle/input").rglob("phresh005.parquet")
    assert digest(path) == PILOT[path.name]
    info = json.loads(path.with_name("source.json").read_bytes())
    assert info["revision"] == LOCK["revision"] and info["sha256"] == PILOT[path.name]
    df = pd.read_parquet(path)
    keys = np.load(checked("intl-keys.npz"))
    for k, column in zip(("groups","labels","splits"), ("group_id","label","split")):
        assert np.array_equal(keys[k].astype(str), df[column].to_numpy().astype(str))
    assert df.groupby("group_id").split.nunique().max() == 1
    ix = np.flatnonzero(df.split.eq("validation"))
    old = np.load(checked("split011.npz"))["pilot"]
    assert not np.intersect1d(old, ix).size
    frame = df.iloc[ix]
    full = frame.coverage.eq(62).to_numpy()
    assert len(frame) == 1554 and full.sum() == 1543 and set(frame.coverage) == {28,62}
    a = np.stack([v[:28] for v in frame.features]).astype("float32")
    abc = np.stack(frame.loc[full,"features"]).astype("float32")
    assert np.isfinite(a).all() and np.isfinite(abc).all() and np.array_equal(a[full], abc[:,:28])
    return frame.label.to_numpy(dtype=int), full, load_npz(checked("intl.npz"))[ix], a, abc, info["split_hash"]


def b3_score(model, x, meta):
    raw = np.clip(model.predict_proba(x)[:,1], 1e-7, 1-1e-7)
    return expit(meta["slope"]*logit(raw)+meta["intercept"])


def plot(rows):
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 3, figsize=(13,4), layout="constrained")
    for ax, k, label in zip(axes, ("recall","fpr","loss"), ("Recall","FPR","Log loss")):
        for name, part in pd.DataFrame(rows).groupby("split"):
            ax.plot(part.trees,part[k],marker="o",label=name)
        ax.set(title=label, xlabel="Trees", xticks=[64,200,400])
        ax.legend()
        ax.grid(alpha=.3)
    fig.suptitle("B1 016 | Development only | Calibration and threshold at each tree count")
    fig.savefig("learning_curve.png", dpi=140)
    plt.close(fig)


def run():
    import catboost
    y, groups, splits, n, lex, num = load_inputs()
    tr, cal, val = [np.flatnonzero(splits == k) for k in ("train","calibration","validation")]
    for tag, ix in zip(("train","calibration","validation"), (tr,cal,val)):
        assert LOCK["summary"][tag] == dict(n=len(ix),positive=int(y[ix].sum()),groups=len(np.unique(groups[ix])))
    py, full, plex, pa, abc, phash = pilot_validation()
    cbm = Path("frozen016.cbm")
    cbm.write_bytes(base64.b64decode(CBM))
    assert digest(cbm) == B3["cbm_sha"]
    cat = catboost.CatBoostClassifier()
    cat.load_model(str(cbm))
    q = b3_score(cat, abc, B3)
    replay = score(py[full],q,B3["threshold"])
    log("B3 REPLAY",replay)
    assert [replay[k] for k in ("tp","fp","tn","fn")] == [485,9,923,126]
    assert abs(replay["brier"]-B3["brier"]) < 1e-6
    linear = LinearSVC(C=4, dual=True, max_iter=5000, random_state=42, class_weight=None)
    trees = ExtraTreesClassifier(n_estimators=400, min_samples_leaf=2, max_features="sqrt",
                                 warm_start=True, n_jobs=2, random_state=42)
    tf = TfidfTransformer(sublinear_tf=True)
    config = dict(run="016",seed=42,device="CPU",gpu="disabled",vram="N/A",timeout_s=1800,
                  sklearn=sklearn.__version__,numpy=np.__version__,catboost=catboost.__version__,
                  lock=LOCK,pilot=PILOT,b3=B3,b3_replay=replay,svm=linear.get_params(),
                  forest=trees.get_params(),tfidf=tf.get_params(),min_df=2,numeric_scale=.12,
                  logistic=LogisticRegression(C=10000).get_params(),search="fixed trial 4 from 015",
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
    common = dict(run="016",seed=42,device="CPU",revision=LOCK["revision"])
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
    p = logistic.predict_proba(margins(bundle,plex,pa))[:,1]
    locks = {}
    for mode in ("primary","reference"):
        t = float(choose(y[val],prob[2],cap(y[val],mode)))
        u, mixed, cuts = route(py,full,p,q,t,mode)
        locks[mode] = dict(b1=t,b3=u)
        for tag, part, truth, scores, cut in [
            ("B1","validation",y[val],prob[2],t), ("B1","pilot",py,p,t),
            ("B3","pilot-full",py[full],q,u), ("B1","pilot-fallback",py[~full],p[~full],t),
            ("B3+B1","pilot-route",py,mixed,cuts)]:
            row = dict(**common,mode=mode,model=tag,split=part,split_hash=scale_hash if part=="validation" else phash,
                       b1_threshold=t,b3_threshold=u,**score(truth,scores,cut))
            if part in ("validation","pilot-full","pilot-route"):
                assert row["fp"] <= cap(truth,mode)
            log("METRIC",row)
            rows.append(row)
    path = Path("research016.joblib")
    joblib.dump(dict(b1=bundle,logistic=logistic,b3=B3,thresholds=locks["primary"],
                     extractor=LOCK["extractor"],status="RESEARCH_ONLY"),path)
    sha = digest(path)
    saved = joblib.load(path)
    assert digest(path) == sha and saved["thresholds"] == locks["primary"]
    again = catboost.CatBoostClassifier()
    again.load_model(str(cbm))
    q2 = b3_score(again,abc,saved["b3"])
    np.testing.assert_allclose(q2,q,atol=1e-12,rtol=0)
    for matrix, numbers, expected in [(plex,pa,p),(lex[val],num[val],prob[2])]:
        restored = saved["logistic"].predict_proba(margins(saved["b1"],matrix,numbers))[:,1]
        np.testing.assert_allclose(restored,expected,atol=1e-12,rtol=0)
        assert np.array_equal(restored >= saved["thresholds"]["b1"],expected >= locks["primary"]["b1"])
    assert np.array_equal(q2 >= saved["thresholds"]["b3"],q >= locks["primary"]["b3"])
    config.update(thresholds=locks,bundle_sha256=sha,replay_ok=True,**usage())
    Path("hyperparameters.json").write_text(json.dumps(config,indent=2))
    pd.DataFrame(history).to_csv("training_history.csv",index=False)
    pd.DataFrame(rows).to_csv("metrics.csv",index=False)
    log("DONE",sha,locks)


if __name__ == "__main__":
    with threadpool_limits(1):
        run()
