"""Paired domain rotation on VN training rows only."""
import hashlib
import json
import resource
import time
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
from scipy.sparse import hstack, load_npz
from scipy.special import expit
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.metrics import log_loss
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC
from threadpoolctl import threadpool_limits

from eval.ml.evaluate import metrics
from phisingml.training.kaggle_005 import choose

LOCK = {}
START = time.monotonic()


def usage():
    return dict(seconds=time.monotonic()-START, cpu_seconds=time.process_time(),
                peak_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)


def log(*args):
    print(*args, usage(), flush=True)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load():
    paths = {}
    for name, sha in LOCK["hashes"].items():
        path, = Path("/kaggle/input").rglob(name)
        if digest(path) != sha:
            raise ValueError(name)
        paths[name] = path
    keys = np.load(paths["vn012-keys.npz"])
    split = keys["splits"]
    groups = keys["groups"]
    assert pd.Series(split).groupby(groups).nunique().max() == 1
    use = split == "train"
    x = np.delete(np.load(paths["schemes012.npz"])["http"][use], LOCK["scheme_column"], axis=1)
    return x, load_npz(paths["vn012.npz"])[use], keys["labels"][use], groups[use], split[use]


def svm_fit(x, lex, y, train, valid, fold, seed):
    keep = np.asarray((lex[train] > 0).sum(axis=0)).ravel() >= 2
    tf = TfidfTransformer(sublinear_tf=True).fit(lex[train][:, keep])
    scale = StandardScaler().fit(x[train])

    def transform(ix):
        return hstack([tf.transform(lex[ix][:, keep]), np.clip(scale.transform(x[ix]), -5, 5)*.12], format="csr")

    model = LinearSVC(C=1, dual=True, max_iter=5000, random_state=seed)
    log("SVM", fold, model.get_params())
    a = transform(train)
    model.fit(a, y[train])
    log("SVM iterations", fold, model.n_iter_, "/", model.max_iter)
    if model.n_iter_ >= model.max_iter:
        raise RuntimeError("SVM convergence")
    scores = [expit(model.decision_function(m)) for m in (a, transform(valid))]
    return scores, int(model.n_iter_)


SEEDS = (42, 2026, 2027)
STEPS = (24, 64, 400)


def forest(seed):
    return ExtraTreesClassifier(n_estimators=400, min_samples_leaf=2, max_features=1.,
                                class_weight="balanced", warm_start=True, n_jobs=2, random_state=seed)


def fingerprint(values):
    return hashlib.sha256(np.asarray(values, dtype="<i8").tobytes()).hexdigest()


def rotations(y, groups, seed):
    cv = StratifiedGroupKFold(5, shuffle=True, random_state=seed)
    folds = [b for _, b in cv.split(y, y, groups)]
    roles = np.empty(len(y), dtype=int)
    for i, ids in enumerate(folds):
        roles[ids] = i
        assert set(y[ids]) == {0, 1}
    assert pd.Series(roles).groupby(groups).nunique().max() == 1
    for i, val in enumerate(folds):
        op = folds[(i+1) % 5]
        full = np.flatnonzero((roles != i) & (roles != (i+1) % 5))
        pos, neg = full[y[full] == 1], full[y[full] == 0]
        sampled = np.random.default_rng(seed+i).choice(neg, size=len(pos), replace=False)
        for sampling, a in [("full", full), ("1to1", np.sort(np.r_[pos, sampled]))]:
            yield i, sampling, a, op, val


def measure(y, ix, prob, step, alpha, common):
    a, b, c = ix
    p, q, r = np.split(prob, [len(a), len(a)+len(b)])
    t = choose(y[b], q, (3*int((y[b] == 0).sum())-1)//200)
    rows = []
    for part, ids, score in zip(("train", "threshold", "validation"), ix, (p, q, r)):
        m = metrics(y[ids], score, t)
        rows.append(dict(**common, model="blend" if alpha else "svm", trees=step, alpha=alpha,
                         split=part, loss=log_loss(y[ids], score), **m, **usage()))
    log("STEP", common["seed"], common["fold"], common["sampling"], step,
        "threshold", t, "train/threshold/validation recall FPR loss",
        [(round(s["recall"], 5), round(s["fpr"], 5), round(s["loss"], 5)) for s in rows])
    return rows


def summarize(df):
    rows = []
    for (seed, model, sampling), part in df.groupby(["seed", "model", "sampling"]):
        valid = part[part.split == "validation"]
        assert len(valid) == 5 and valid.n.sum() == 7269
        tp, fp, tn, fn = valid[["tp", "fp", "tn", "fn"]].sum()
        recall, fpr = tp/(tp+fn), fp/(fp+tn)
        passed = (5*valid.tp >= 4*(valid.tp+valid.fn)) & (50*valid.fp < valid.fp+valid.tn)
        rows.append(dict(seed=seed, model=model, sampling=sampling, tp=tp, fp=fp, tn=tn, fn=fn,
                         recall=recall, fpr=fpr, passed=5*tp >= 4*(tp+fn) and 50*fp < fp+tn,
                         folds_passed=passed.sum(), recall_sd=valid.recall.std(),
                         mean_fold_gap=part[part.split == "train"].recall.mean()-valid.recall.mean()))
    return pd.DataFrame(rows)


def plot(df):
    fig, axes = plt.subplots(2, 3, figsize=(13, 7), layout="constrained")
    for axrow, sampling in zip(axes, ("full", "1to1")):
        part = df[df.sampling == sampling]
        for ax, key, title in zip(axrow, ("recall", "fpr", "loss"), ("Recall", "FPR", "Log loss")):
            for split in ("train", "validation"):
                values = part[part.split == split].groupby("trees")[key].mean()
                ax.plot(range(4), values.reindex([0, *STEPS]), marker="o", label=split)
            ax.set_xticks(range(4), ["SVM", "+24", "+64", "+400"])
            ax.set_title(sampling+" | "+title)
            ax.grid(alpha=.25)
            ax.legend()
    fig.suptitle("VN 014 | Mean of 15 rotations | SVM alone and 15% Extra Trees by tree count")
    fig.savefig("learning_curve.png", dpi=140)
    plt.close(fig)


def run():
    x, lex, y, groups, split = load()
    assert set(split) == {"train"} and np.bincount(y).tolist() == [6043, 1226]
    assert np.isfinite(x).all() and np.isfinite(lex.data).all()
    cfg = dict(run="014", device="CPU", gpu="disabled", vram="N/A", timeout_s=900,
               hashes=LOCK["hashes"], revision=LOCK["revision"], seeds=SEEDS, trees=STEPS,
               sklearn=sklearn.__version__, numpy=np.__version__, counts=np.bincount(y).tolist(),
               svm=LinearSVC(C=1, dual=True, max_iter=5000).get_params(),
               forest=forest(42).get_params(), random_state="both estimators use fold partition seed",
               tfidf=TfidfTransformer(sublinear_tf=True).get_params(), min_df=2, numeric_scale=.12,
               alpha=.15, search="fixed trial 19 ablation, no Optuna", loss="uncalibrated log loss",
               sampling=["full", "1to1"], folds=5, threshold="max recall at FPR < 0.015 on next fold")
    log("CONFIG", cfg)
    probe = forest(42).set_params(n_estimators=2).fit(x[:128], y[:128])
    assert np.isfinite(probe.predict_proba(x[:8])).all()
    history, results = [], []
    for seed in SEEDS:
        for fold, sampling, a, b, c in rotations(y, groups, seed):
            log("FIT", seed, fold, sampling, [np.bincount(y[i]).tolist() for i in (a, b, c)])
            other = np.r_[b, c]
            scores, iterations = svm_fit(x, lex, y, a, other, fold, seed)
            s = np.concatenate(scores)
            common = dict(run="014", device="CPU", seed=seed, fold=fold, sampling=sampling,
                          revision=LOCK["revision"], split_hash=LOCK["hashes"]["vn012-keys.npz"],
                          train_hash=fingerprint(a), threshold_hash=fingerprint(b), val_hash=fingerprint(c),
                          iterations=iterations)
            rows = measure(y, (a, b, c), s, 0, 0, common)
            results.extend(rows)
            history.extend(rows)
            trees = forest(seed)
            log("EXTRA", trees.get_params())
            for step in STEPS:
                trees.set_params(n_estimators=step).fit(x[a], y[a])
                p = .85*s + .15*trees.predict_proba(x[np.r_[a, other]])[:, 1]
                rows = measure(y, (a, b, c), p, step, .15, common)
                history.extend(rows)
            results.extend(rows)
    history = pd.DataFrame(history)
    final = pd.DataFrame(results)
    summary = summarize(final)
    log("BY SEED", summary.to_string(index=False))
    aggregate = summary.groupby(["model", "sampling"]).agg(
        recall=("recall", "mean"), recall_sd=("recall", "std"), fpr=("fpr", "mean"),
        fpr_sd=("fpr", "std"), folds_passed=("folds_passed", "sum"), seeds_passed=("passed", "sum"),
        mean_fold_gap=("mean_fold_gap", "mean"))
    log("SUMMARY", aggregate.to_string())
    plot(history)
    history.to_csv("training_history.csv", index=False)
    final.to_csv("metrics.csv", index=False)
    summary.to_csv("by_seed.csv", index=False)
    aggregate.to_csv("summary.csv")
    cfg.update(**usage())
    Path("hyperparameters.json").write_text(json.dumps(cfg, indent=2))
    log("DONE", len(history), len(final))


if __name__ == "__main__":
    with threadpool_limits(1):
        run()
