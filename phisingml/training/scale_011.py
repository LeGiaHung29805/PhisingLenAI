"""Kaggle CPU learning curve. Choose on development and open confirmation once."""
import gc
import hashlib
import json
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from scipy.sparse import hstack, load_npz, vstack
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC
from threadpoolctl import threadpool_limits
from eval.ml.evaluate import group_ci, metrics
from phisingml.training.kaggle_005 import choose

LOCK = {}
PILOT = {}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def checked(name):
    path, = Path("/kaggle/input").rglob(name)
    if digest(path) != (PILOT if name.startswith("intl") else LOCK["hashes"])[name]:
        raise ValueError(name)
    return path


def milestones(groups):
    # Training groups are contiguous and in a seeded random order.
    ends = np.flatnonzero(np.r_[groups[1:] != groups[:-1], True])+1
    if len(np.unique(groups)) != len(ends):
        raise ValueError("Training groups not contiguous")
    sizes = {}
    for target in (10889, 50000, 100000):
        if target <= len(groups):
            sizes[int(ends[np.searchsorted(ends, target)])] = str(target)
    sizes[len(groups)] = "full"
    return sizes


def load_inputs():
    parts = np.load(checked("split011.npz"))
    y, groups, splits, old = [parts[k] for k in ("labels", "groups", "splits", "pilot")]
    assert set(splits) == {"train", "calibration", "validation", "confirmation"}
    assert pd.Series(splits).groupby(groups).nunique().max() == 1
    assert np.array_equal(y == -1, splits == "confirmation")
    n = int((splits == "train").sum())
    assert (splits[:n] == "train").all() and (splits[old >= 0] == "train").all()
    existing = old[old >= 0]
    pilot_keys = np.load(checked("intl-keys.npz"))
    assert (pilot_keys["splits"][existing] == "train").all()
    assert np.array_equal(pilot_keys["labels"][existing], y[old >= 0])
    combined = vstack([load_npz(checked("lex011.npz")),
                       load_npz(checked("intl.npz"))[existing]], format="csr")
    positions = np.r_[np.flatnonzero(old < 0), np.flatnonzero(old >= 0)]
    assert combined.shape == (len(y), 2**21)
    numeric = np.load(checked("numeric011.npy"))
    assert numeric.shape == (len(y), 28) and np.isfinite(numeric).all()
    return y, groups, splits, n, combined[np.argsort(positions)], numeric


def margins(bundle, counts, num):
    keep, tf, scaler, svm, trees = bundle
    text = tf.transform(counts[:, keep])
    x = hstack([text, np.clip(scaler.transform(num), -5, 5)*.12], format="csr")
    return np.column_stack([svm.decision_function(x), trees.predict_proba(num)[:, 1]])


def fit(counts, num, y):
    keep = np.asarray((counts > 0).sum(axis=0)).ravel() >= 2
    tf = TfidfTransformer(sublinear_tf=True)
    text = tf.fit_transform(counts[:, keep])
    scaler = StandardScaler().fit(num)
    x = hstack([text, np.clip(scaler.transform(num), -5, 5)*.12], format="csr")
    svm = LinearSVC(C=1, dual=True, random_state=42, max_iter=5000).fit(x, y)
    if svm.n_iter_ >= svm.max_iter:
        raise RuntimeError("SVM did not converge")
    trees = ExtraTreesClassifier(n_estimators=400, random_state=42, n_jobs=2,
                                 min_samples_leaf=2).fit(num, y)
    return keep, tf, scaler, svm, trees


def rank(m):
    return m["recall"], -m["fpr"], m["pr_auc"]


def run():
    import resource
    start = time.monotonic()
    y, groups, splits, n, counts, num = load_inputs()
    cal, val, hold = [splits == k for k in ("calibration", "validation", "confirmation")]
    budget = (3*int((y[val] == 0).sum())-1)//200
    base = dict(run="011", device="CPU", model="B1-SVM-ExtraTrees", seed=42,
                revision=LOCK["revision"], split_hash=LOCK["hashes"]["split011.npz"],
                sklearn=sklearn.__version__)
    # Smoke check on a tiny training subset.
    ix = np.r_[np.flatnonzero(y[:n] == 0)[:32], np.flatnonzero(y[:n] == 1)[:32]]
    smoke = fit(counts[ix], num[ix], y[ix])
    assert np.isfinite(margins(smoke, counts[ix], num[ix])).all()
    del smoke
    best = None
    rows = []
    path = Path("candidate011.joblib")
    for size, target in milestones(groups[:n]).items():
        tick = time.monotonic()
        bundle = fit(counts[:size], num[:size], y[:size])
        platt = LogisticRegression(C=10000).fit(margins(bundle, counts[cal], num[cal]), y[cal])
        elapsed = time.monotonic()-tick
        p = platt.predict_proba(margins(bundle, counts[val], num[val]))[:, 1]
        t = choose(y[val], p, budget)
        row = dict(**base, split="validation", target=target, fit_n=size,
                   fit_positive=int(y[:size].sum()), fit_groups=len(np.unique(groups[:size])),
                   fit_seconds=elapsed, **metrics(y[val], p, t))
        rows.append(row)
        print(target, size, row["recall"], row["fpr"], elapsed, flush=True)
        if best is None or rank(row) > rank(best):
            joblib.dump((bundle, platt, t), path)
            best = row
        del bundle, platt
        gc.collect()
    sha = digest(path)
    pd.DataFrame(rows).to_csv("selection-011.csv", index=False)
    print("Locked", sha, best["fit_n"], best["threshold"], flush=True)
    bundle, platt, threshold = joblib.load(path)
    assert threshold == best["threshold"] and digest(path) == sha
    score = platt.predict_proba(margins(bundle, counts[hold], num[hold]))[:, 1]
    truth = np.load(checked("hold011.npy"))
    assert len(truth) == len(score) and set(truth) == {0, 1}
    m = metrics(truth, score, threshold)
    ci = group_ci(truth, {"B1": (score >= threshold).astype(int)}, groups[hold], 2000, 42)["B1"]
    rows.append({**best, **m, "split":"confirmation", "sha256":sha,
                 "recall_low":ci["recall"][0], "recall_high":ci["recall"][1],
                 "fpr_low":ci["fpr"][0], "fpr_high":ci["fpr"][1],
                 "peak_mib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,
                 "total_seconds":time.monotonic()-start, "bytes":path.stat().st_size})
    pd.DataFrame(rows).to_csv("metrics-011.csv", index=False)
    print(rows[-1])


if __name__ == "__main__":
    with threadpool_limits(1):
        run()
