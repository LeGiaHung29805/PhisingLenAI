"""Run 015 on Kaggle. Screen on training folds only, never export fitted weights."""
import gc
import hashlib
import json
import resource
import time
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import optuna
import pandas as pd
import sklearn
from scipy.sparse import hstack, load_npz, vstack
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC
from threadpoolctl import threadpool_limits

from eval.ml.evaluate import metrics
from phisingml.training.scale_011 import digest, checked, load_inputs, margins
from phisingml.training.kaggle_005 import choose

LOCK = {}
PILOT = {}
GRID = {"C": [.25, 1., 4.], "class_weight": [None, "balanced"]}
BASE = {"C": 1., "class_weight": None}
STEPS = (64, 200, 400)
START = time.monotonic()


def usage():
    return dict(seconds=time.monotonic()-START, cpu_seconds=time.process_time(),
                peak_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)


def log(*args):
    print(*args, usage(), flush=True)


def train_only():
    y, groups, splits, n, counts, num = load_inputs()
    assert n == 89827 and sum(y[:n]) == 22707 and len(np.unique(groups[:n])) == 72208
    assert np.isfinite(counts[:n].data).all()
    return y[:n].copy(), groups[:n].copy(), counts[:n], num[:n].copy()


def forest(seed):
    return ExtraTreesClassifier(n_estimators=400, min_samples_leaf=2, warm_start=True,
                                max_features="sqrt", n_jobs=2, random_state=seed)


def svm(params, seed):
    return LinearSVC(**params, dual=True, max_iter=5000, random_state=seed)


def prepare(y, groups, counts, num):
    roles = np.full(len(y), -1)
    cv = StratifiedGroupKFold(5, shuffle=True, random_state=42)
    for i, (_, ids) in enumerate(cv.split(num, y, groups)):
        roles[ids] = i
    assert roles.min() == 0 and pd.Series(roles).groupby(groups).nunique().max() == 1
    fold_hash = hashlib.sha256(roles.astype("<i8").tobytes()).hexdigest()
    folds = []
    for i in range(5):
        cal, val = roles == (i+1)%5, roles == i
        a, b, c = [np.flatnonzero(mask) for mask in (~(cal|val), cal, val)]
        assert all(set(y[ix]) == {0, 1} for ix in (a, b, c))
        keep = np.asarray((counts[a] > 0).sum(axis=0)).ravel() >= 2
        tf = TfidfTransformer(sublinear_tf=True).fit(counts[a][:, keep])
        scale = StandardScaler().fit(num[a])
        text = tf.transform(counts[:, keep])
        x = hstack([text, np.clip(scale.transform(num), -5, 5)*.12], format="csr")
        log("FOLD", i, fold_hash, "train/cal/val", [np.bincount(y[ix]).tolist() for ix in (a,b,c)])
        folds.append(((a,b,c), x, (keep,tf,scale)))
    return folds, fold_hash


def plot(history, winner):
    fig, axes = plt.subplots(1, 3, figsize=(13, 4), layout="constrained")
    subset = history[(history.trial == winner) & (history.seed == 42)]
    for ax, key, title in zip(axes, ("recall", "fpr", "loss"), ("Recall", "FPR", "Log loss")):
        for split in ("train", "validation"):
            curve = subset[subset.split == split].groupby("trees")[key].mean()
            ax.plot(curve.index, curve, marker="o", label=split)
        ax.set(title=title, xlabel="Trees", xticks=STEPS)
        ax.legend()
        ax.grid(alpha=.25)
    fig.suptitle(f"B1 015 | Trial {winner} | 5-fold means, calibration and screening threshold per step")
    fig.savefig("learning_curve.png", dpi=140)
    plt.close(fig)


def run():
    y, groups, counts, num = train_only()
    config = dict(run="015", device="CPU", gpu="disabled", vram="N/A", timeout_s=10800,
                  seed=42, repeats=[2026, 2027], sklearn=sklearn.__version__, optuna=optuna.__version__,
                  numpy=np.__version__, grid=GRID, sampler="GridSampler", objective="mean recall, FPR < 0.015",
                  lock=LOCK, pilot=PILOT, steps=STEPS, svm=svm(BASE,42).get_params(),
                  forest=forest(42).get_params(), calibration=LogisticRegression(C=10000).get_params(),
                  tfidf=TfidfTransformer(sublinear_tf=True).get_params(), numeric_scale=.12,
                  min_df=2, loss="evaluation log loss", counts=np.bincount(y).tolist())
    log("CONFIG", config)
    probe = forest(42).set_params(n_estimators=2).fit(num[:256], y[:256])
    assert np.isfinite(probe.predict_proba(num[:8])).all()
    folds, fold_hash = prepare(y, groups, counts, num)
    config["fold_hash"] = fold_hash
    history, results, cache = [], [], {}

    def evaluate(params, seed, trial):
        log("BEGIN", trial, seed, params, svm(params,seed).get_params())
        last = []
        for i, ((a,b,c), x, transforms) in enumerate(folds):
            linear = svm(params, seed).fit(x[a], y[a])
            log("SVM", trial, seed, i, linear.n_iter_, "/", linear.max_iter)
            if linear.n_iter_ >= linear.max_iter:
                raise RuntimeError("SVM convergence")
            raw = linear.decision_function(x)
            key = (seed, i)
            if key not in cache:
                model = forest(seed)
                cache[key] = {}
                for step in STEPS:
                    model.set_params(n_estimators=step).fit(num[a], y[a])
                    cache[key][step] = model.predict_proba(num)[:, 1]
                    log("TREES", seed, i, step, "/", STEPS[-1])
                check = c[:16]
                replay = margins((*transforms, linear, model), counts[check], num[check])
                np.testing.assert_allclose(replay, np.column_stack([raw[check], cache[key][400][check]]),
                                           rtol=1e-6, atol=1e-7)
                del model
                gc.collect()
            for step in STEPS:
                z = np.column_stack([raw, cache[key][step]])
                cal = LogisticRegression(C=10000).fit(z[b], y[b])
                if cal.n_iter_.max() >= cal.max_iter:
                    raise RuntimeError("Calibration convergence")
                p = cal.predict_proba(z)[:, 1]
                t = choose(y[c], p[c], (3*int((y[c] == 0).sum())-1)//200)
                for part, ids in (("train",a), ("calibration",b), ("validation",c)):
                    row = dict(run="015", device="CPU", model="B1", seed=seed, trial=trial,
                               C=params["C"], weight=params["class_weight"] or "none", fold=i,
                               split=part, revision=LOCK["revision"], split_hash=LOCK["hashes"]["split011.npz"],
                               fold_hash=fold_hash, trees=step, svm_iter=linear.n_iter_,
                               logistic_iter=int(cal.n_iter_[0]), loss=log_loss(y[ids], p[ids]),
                               **metrics(y[ids], p[ids], t), **usage())
                    history.append(row)
                    if step == 400:
                        results.append(row)
                log("STEP", trial, seed, i, step, "logistic", cal.n_iter_.tolist(), "recall FPR loss",
                    [(round(r["recall"],5), round(r["fpr"],5), round(r["loss"],5)) for r in history[-3:]])
            last.append(row)
        recall, fpr = [float(np.mean([r[k] for r in last])) for k in ("recall","fpr")]
        log("END", trial, seed, params, recall, fpr)
        pd.DataFrame(history).to_csv("training_history.csv", index=False)
        pd.DataFrame(results).to_csv("metrics.csv", index=False)
        return recall, fpr

    study = optuna.create_study(direction="maximize", sampler=optuna.samplers.GridSampler(GRID, seed=42))

    def objective(trial):
        params = {k:trial.suggest_categorical(k, v) for k,v in GRID.items()}
        recall, fpr = evaluate(params, 42, trial.number)
        trial.set_user_attr("fpr", fpr)
        return recall

    def save(study, trial):
        log("TRIAL", trial.number, trial.state.name, trial.duration, trial.params)
        study.trials_dataframe().to_csv("trials.csv", index=False)

    study.optimize(objective, n_trials=6, callbacks=[save])
    assert len({tuple(t.params.items()) for t in study.trials}) == 6
    best = max(study.trials, key=lambda t: (t.value, -t.user_attrs["fpr"], t.params == BASE))
    config.update(best=best.number, best_params=best.params)
    log("SELECTED", best.number, best.params)
    for seed in (2026, 2027):
        for t in study.trials:
            if t.params == BASE or t.number == best.number:
                evaluate(t.params, seed, t.number)
    df = pd.DataFrame(results)
    summary = df[df.split == "validation"].groupby(["seed","trial","C","weight"]).agg(
        recall=("recall","mean"), recall_sd=("recall","std"), fpr=("fpr","mean"),
        tp=("tp","sum"), fp=("fp","sum"), tn=("tn","sum"), fn=("fn","sum"))
    summary.to_csv("summary.csv")
    plot(pd.DataFrame(history), best.number)
    config.update(**usage())
    Path("hyperparameters.json").write_text(json.dumps(config, indent=2))
    log("DONE", len(history), len(results), summary.to_string())


if __name__ == "__main__":
    with threadpool_limits(1):
        run()
