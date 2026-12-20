"""B1 VN screening. Only training folds are visible to Optuna."""
import hashlib
import json
import resource
import time
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import optuna
import pandas as pd
import sklearn
from scipy.sparse import hstack, load_npz
from scipy.special import expit
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC
from threadpoolctl import threadpool_limits

from eval.ml.evaluate import metrics
from phisingml.training.kaggle_005 import choose

LOCK = {}
SPACE = dict(trees=[96, 192, 400], leaf=[1, 2, 4, 8], fraction=[.2, .5, 1.],
             weight=[None, "balanced"], alpha=[.15, .35, .55, .75])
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
    use = np.isin(split, ["train", "calibration", "operating"])
    x = np.delete(np.load(paths["schemes012.npz"])["http"][use], LOCK["scheme_column"], axis=1)
    return x, load_npz(paths["vn012.npz"])[use], keys["labels"][use], groups[use], split[use]


def svm_fit(x, lex, y, train, valid, fold):
    keep = np.asarray((lex[train] > 0).sum(axis=0)).ravel() >= 2
    tf = TfidfTransformer(sublinear_tf=True).fit(lex[train][:, keep])
    scale = StandardScaler().fit(x[train])

    def transform(ix):
        return hstack([tf.transform(lex[ix][:, keep]), np.clip(scale.transform(x[ix]), -5, 5)*.12], format="csr")

    model = LinearSVC(C=1, dual=True, max_iter=5000, random_state=42)
    log("SVM", fold, model.get_params())
    a = transform(train)
    model.fit(a, y[train])
    log("SVM iterations", fold, model.n_iter_, "/", model.max_iter)
    if model.n_iter_ >= model.max_iter:
        raise RuntimeError("SVM convergence")
    scores = [expit(model.decision_function(m)) for m in (a, transform(valid))]
    return scores, (keep, tf, scale, model)


def forest(p):
    return ExtraTreesClassifier(n_estimators=p["trees"], min_samples_leaf=p["leaf"],
                                max_features=p["fraction"], class_weight=p["weight"],
                                warm_start=True, n_jobs=2, random_state=42)


def cutoff(y, p):
    return choose(y, p, (3*int((y == 0).sum())-1)//200)


def plot(history, best):
    subset = history[history.trial == best]
    fig, axes = plt.subplots(1, 3, figsize=(13, 4), layout="constrained")
    for ax, key, title in zip(axes, ["recall", "fpr", "loss"], ["Recall", "False positive rate", "Log loss"]):
        for split, part in subset.groupby("split"):
            curve = part.groupby("trees")[key].mean()
            ax.plot(curve.index, curve, marker="o", label=split)
        ax.set(title=title, xlabel="Trees", xticks=curve.index)
        ax.legend()
        ax.grid(alpha=.25)
    fig.suptitle(f"B1 VN 013 | Trial {best} | 5-fold means, threshold selected per validation fold and step")
    fig.savefig("learning_curve.png", dpi=150)
    plt.close(fig)


def run():
    x, lex, y, groups, split = load()
    tr, cal, op = [np.flatnonzero(split == s) for s in ("train", "calibration", "operating")]
    assert list(map(len, (tr, cal, op))) == [7269, 2417, 2439]
    platt = LogisticRegression(C=10, max_iter=2000)
    config = dict(run="013", seed=42, device="CPU", gpu="disabled", vram="N/A", timeout_s=900,
                  sklearn=sklearn.__version__, optuna=optuna.__version__, numpy=np.__version__,
                  sampler="TPESampler", objective="mean fold recall at FPR < 0.015", space=SPACE,
                  trials=20, folds=5, calibration=platt.get_params(), hashes=LOCK["hashes"],
                  counts={s:np.bincount(y[split == s]).tolist() for s in np.unique(split)},
                  revision=LOCK["revision"], tfidf=TfidfTransformer(sublinear_tf=True).get_params(),
                  numeric_scale=.12, min_df=2, loss="evaluation log loss, not training objective")
    log("CONFIG", config)
    assert np.isfinite(forest(dict(trees=2, leaf=2, fraction=.2, weight=None)).fit(
        x[tr[:128]], y[tr[:128]]).predict_proba(x[tr[:8]])).all()
    folds, iterations = [], []
    cv = StratifiedGroupKFold(5, shuffle=True, random_state=42)
    for fold, (a, b) in enumerate(cv.split(x[tr], y[tr], groups[tr])):
        a, b = tr[a], tr[b]
        assert not set(groups[a]).intersection(groups[b])
        scores, bundle = svm_fit(x, lex, y, a, b, fold)
        iterations.append(int(bundle[-1].n_iter_))
        folds.append((a, b, scores))
    config.update(svm=bundle[-1].get_params(), svm_iterations=iterations)
    history, results = [], []
    common = dict(run="013", model="B1-VN", device="CPU", seed=42, revision=LOCK["revision"],
                  split_hash=LOCK["hashes"]["vn012-keys.npz"])

    def measure(trial, fold, trees, part, ix, p, t):
        return dict(**common, trial=trial, fold=fold, trees=trees, split=part,
                    loss=log_loss(y[ix], p), **metrics(y[ix], p, t), **usage())

    def objective(trial):
        params = {k:trial.suggest_categorical(k, v) for k, v in SPACE.items()}
        log("TRIAL", trial.number, "/ 19", params, forest(params).get_params())
        recalls = []
        for fold, (a, b, scores) in enumerate(folds):
            model = forest(params)
            for step in (24, 64, params["trees"]):
                model.set_params(n_estimators=step).fit(x[a], y[a])
                p, q = [(1-params["alpha"])*s + params["alpha"]*model.predict_proba(x[ix])[:, 1]
                        for ix, s in zip((a, b), scores)]
                t = cutoff(y[b], q)
                rows = [measure(trial.number, fold, step, "train", a, p, t),
                        measure(trial.number, fold, step, "validation", b, q, t)]
                history.extend(rows)
                log("trial/fold/trees", trial.number, fold, step, "train/val recall,FPR,loss",
                    [(round(r["recall"], 4), round(r["fpr"], 4), round(r["loss"], 4)) for r in rows])
            results.extend(rows)
            recalls.append(rows[-1]["recall"])
        return float(np.mean(recalls))

    study = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=42))
    study.enqueue_trial(dict(trees=400, leaf=2, fraction=.2, weight=None, alpha=.35))

    def save_trial(study, trial):
        log("END", trial.number, trial.state.name, trial.duration, trial.value)
        study.trials_dataframe().to_csv("trials.csv", index=False)
        pd.DataFrame(history).to_csv("training_history.csv", index=False)

    study.optimize(objective, n_trials=20, callbacks=[save_trial])
    best = study.best_trial
    params = best.params
    log("BEST", best.number, params, best.value)
    plot(pd.DataFrame(history), best.number)
    (s, v), bundle = svm_fit(x, lex, y, tr, np.r_[cal, op], "refit")
    model = forest(params)
    for step in (24, 64, params["trees"]):
        model.set_params(n_estimators=step).fit(x[tr], y[tr])
        log("REFIT trees", step)
    score = np.empty(len(y))
    score[np.r_[tr, cal, op]] = np.r_[s, v]
    score = (1-params["alpha"])*score + params["alpha"]*model.predict_proba(x)[:, 1]
    platt.fit(score[cal, None], y[cal])
    log("Platt iterations", platt.n_iter_, "/", platt.max_iter)
    assert platt.n_iter_.max() < platt.max_iter
    p = platt.predict_proba(score[:, None])[:, 1]
    t = cutoff(y[op], p[op])
    for tag, ix in (("refit", tr), ("calibration", cal), ("operating", op)):
        row = measure(best.number, -1, step, tag, ix, p[ix], t)
        log("FINAL", row)
        results.append(row)
    joblib.dump((bundle, model, params["alpha"], platt, t), "research013.joblib")
    config.update(best=best.number, best_params=params, forest=model.get_params(),
                  refit_iterations=int(bundle[-1].n_iter_), platt_iterations=platt.n_iter_.tolist(),
                  artifact_sha256=digest(Path("research013.joblib")), **usage())
    Path("hyperparameters.json").write_text(json.dumps(config, indent=2))
    pd.DataFrame(results).to_csv("metrics.csv", index=False)
    log("DONE", config["artifact_sha256"])


if __name__ == "__main__":
    with threadpool_limits(1):
        run()
