"""Kaggle-only frozen B1 diagnostic. No fitting or holdout scoring."""
import hashlib
import json
from pathlib import Path
import time

import joblib
import numpy as np
import pandas as pd
import sklearn
from scipy.sparse import hstack, load_npz, vstack
from sklearn.feature_extraction.text import HashingVectorizer
from threadpoolctl import threadpool_limits

from eval.ml.evaluate import metrics
from phisingml.training.scale_011 import digest, checked, load_inputs, margins
from phisingml.training.kaggle_005 import choose
from phisingml.training.evaluate_017 import verified

CONFIG = None
AUDIT = None
PAIRS = None
LOCK = None
PILOT = None


def fingerprint(x, a, y):
    x = x.tocsr()
    x.sort_indices()
    for i, label in enumerate(y):
        j, k = x.indptr[i:i+2]
        yield hashlib.sha256(bytes([int(label)]) + a[i].tobytes() +
                             x.indices[j:k].tobytes() + x.data[j:k].tobytes()).digest()


def matched(x, a, y):
    files = {k:verified(k, v) for k, v in PAIRS["hashes"].items()}
    data = np.load(files["pair019-keys.npz"])
    px = load_npz(files["pair019.npz"])
    pa = np.load(files["pair019.npy"])
    py = data["labels"]
    assert np.all(py[::2] == py[1::2]) and np.all(pa[::2,3] + pa[1::2,3] == 1)
    assert np.array_equal(pa[::2,1], pa[1::2,1])
    seen = set(fingerprint(x, a, y))
    keep = np.repeat([h in seen for h in fingerprint(px[::2], pa[::2], py[::2])], 2)
    assert set(py[keep]) == {0, 1}
    return px[keep], pa[keep], py[keep]


def component_scores(model, x, a):
    bundle = model["b1"]
    _, _, scaler, svm, _ = bundle
    z = margins(bundle, x, a)
    numeric = (np.clip(scaler.transform(a), -5, 5)*.12) @ svm.coef_[0, -28:]
    lexical = z[:,0] - numeric - svm.intercept_[0]
    return dict(svm=z[:,0], trees=z[:,1], combined=model["logistic"].predict_proba(z)[:,1],
                numeric=numeric, lexical=lexical)


def counts(y, pred):
    p, n = y == 1, y == 0
    tp, fp = int((p & pred).sum()), int((n & pred).sum())
    return dict(n=len(y), tp=tp, fn=int(p.sum())-tp, fp=fp if n.any() else None,
                tn=int(n.sum())-fp if n.any() else None,
                recall=float(pred[p].mean()) if p.any() else None,
                fpr=float(pred[n].mean()) if n.any() else None)


def partitions(a, x):
    col = HashingVectorizer(analyzer="char", ngram_range=(4,4), n_features=2**21,
                            alternate_sign=False).transform(["www."]).indices[0]
    www = np.asarray(x[:,col].toarray()).ravel() > 0
    path = np.select([a[:,3] == 0, (a[:,3] == 1) & (a[:,5] == 1)], ["empty","slash"], "other")
    host = np.select([a[:,1] <= 12, a[:,1] <= 20], ["small","medium"], "large")
    return dict(path=path, host=host, query=a[:,4] > 0, https=a[:,21] == 1, www=www,
                root=np.char.add(path,np.where(www,"_www","_no_www")))


def run():
    import resource
    global LOCK, PILOT
    start = time.monotonic()
    LOCK, PILOT = CONFIG["016"]["lock"], CONFIG["016"]["pilot"]
    assert LOCK == CONFIG["018"]["lock"]
    models, cuts = {}, {}
    for v, cfg in CONFIG.items():
        assert cfg["sklearn"] == sklearn.__version__
        m = joblib.load(verified("research"+v+".joblib",cfg["bundle_sha256"]))
        assert m["extractor"] == AUDIT["extractor"] == LOCK["extractor"]
        assert m["thresholds"] == cfg["thresholds"].get("primary",cfg["thresholds"])
        models[v] = m
        cuts[v] = {"combined":m["thresholds"]["b1"]}
    y, groups, splits, _, lex, num = load_inputs()
    results, slices, swaps, pairs, overlap = [], [], [], [], []
    for source in ("validation","train","uci","rmit"):
        if source in ("validation","train"):
            ix = np.flatnonzero(splits == source)
            a, x, truth, g = num[ix], lex[ix], y[ix], groups[ix]
            key = LOCK["hashes"]["split011.npz"]
            assert LOCK["summary"][source] == dict(n=len(ix),positive=int(truth.sum()),groups=len(np.unique(g)))
        else:
            hashes = AUDIT["hashes"]
            def get(suffix):
                name = source+"017"+suffix
                return verified(name,hashes[name])
            data = np.load(get("-keys.npz"))
            a, x, truth, g = np.load(get(".npy")), load_npz(get(".npz")), data["labels"], data["groups"]
            key = hashes[source+"017-keys.npz"]
            if source == "uci":
                px, pa, py = matched(x,a,truth)
        assert x.shape == (len(truth),2**21) and a.shape == (len(truth),28)
        strata = partitions(a,x)
        for v, model in models.items():
            scores = component_scores(model,x,a)
            if source == "validation":
                for name in ("svm","trees"):
                    cuts[v][name] = float(choose(truth,scores[name],46))
                print("LOCK",v,cuts[v],flush=True)
            predictions = {}
            for name,t in cuts[v].items():
                pred = scores[name] >= t
                predictions[name] = pred
                row = dict(version=v,source=source,component=name,threshold=t,split_hash=key,
                           **counts(truth,pred))
                if name == "combined":
                    expected = {"validation":[(795,45),(798,44)], "uci":[(53050,50709),(53694,58989)],
                                "rmit":[(177,None),(177,None)]}
                    if source in expected:
                        assert (row["tp"],row["fp"]) == expected[source][int(v=="018")]
                    if source != "rmit":
                        row.update(metrics(truth,scores[name],t))
                results.append(row)
                print("RESULT",row,flush=True)
            for other in models:
                cut = cuts[other]["combined"]
                swaps.append(dict(source=source,score_version=v,threshold_version=other,
                                  threshold=cut,**counts(truth,scores["combined"] >= cut)))
            for i in range(8):
                code = predictions["combined"]*4 + predictions["trees"]*2 + predictions["svm"]*1
                mask = code == i
                overlap.append(dict(source=source,version=v,combined=i>>2,trees=(i>>1)&1,svm=i&1,
                                    positives=int(truth[mask].sum()), negatives=int((truth[mask]==0).sum())))
            for axis, vals in strata.items():
                for level in np.unique(vals):
                    mask = vals == level
                    neg = mask & (truth == 0)
                    means = {k+"_negative_mean":float(s[neg].mean()) if neg.any() else None
                             for k,s in scores.items()}
                    slices.append(dict(version=v,source=source,axis=axis,level=level,
                                       groups=len(np.unique(g[mask])),**means,
                                       **counts(truth[mask],predictions["combined"][mask])))
            if source == "uci":
                z = component_scores(model,px,pa)
                for label in (0,1):
                    for length in (0,1):
                        mask = (py[::2]==label) & (pa[::2,3]==length)
                        if not mask.any():
                            continue
                        for name,t in cuts[v].items():
                            before, after = z[name][::2][mask], z[name][1::2][mask]
                            b, c = before >= t, after >= t
                            pairs.append(dict(version=v,label=label,original_path_length=length,
                                              component=name,n=len(b),before=int(b.sum()),after=int(c.sum()),
                                              up=int((~b & c).sum()),down=int((b & ~c).sum()),
                                              mean_change=float(np.mean(after-before))))
    for name, rows in dict(metrics=results,strata=slices,cross=swaps,pairs=pairs,overlap=overlap).items():
        pd.DataFrame(rows).assign(run="019",device="CPU",seed=42).to_csv(name+".csv",index=False)
    info = dict(run="019",sklearn=sklearn.__version__,device="CPU",fit=False,thresholds=cuts,
                revision=LOCK["revision"],bundles={v:c["bundle_sha256"] for v,c in CONFIG.items()},
                seconds=time.monotonic()-start,cpu_seconds=time.process_time(),
                peak_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
    Path("audit.json").write_text(json.dumps(info,indent=2))
    print("DONE",info,flush=True)


if __name__ == "__main__":
    with threadpool_limits(1):
        run()
