"""Tune offline by grouped train CV and evaluate three preselected configurations."""
import argparse
import subprocess
from pathlib import Path

import numpy as np
from sklearn.base import clone
from sklearn.metrics import average_precision_score
from threadpoolctl import threadpool_limits

from eval.ml.evaluate import group_ci, threshold
from phisingml.training.ablation import source_from_baseline
from phisingml.training.train_baselines import ALL, CAP, THREADS, URL, candidates, fit, load, save, score

TRIALS = 20
SEED = 42


def param_grid(seed):
    rng = np.random.default_rng(seed)
    options = [(6, 180, .08)]
    while len(options) < TRIALS:
        option = (int(rng.integers(3, 9)), int(rng.choice([100, 150, 220, 300])),
                  float(rng.choice([.035, .05, .075, .10, .15])))
        if option not in options:
            options.append(option)
    return options


def configure(template, params, seed):
    depth, trees, rate = params
    model = clone(template)
    if model.__class__.__name__ == "CatBoostClassifier":
        return model.set_params(depth=depth, iterations=trees, learning_rate=rate, random_seed=seed)
    return model.set_params(max_depth=depth, n_estimators=trees,
                            learning_rate=rate, random_state=seed)


def select_fit(x, y, method, seed):
    counts = np.bincount(y, minlength=2)
    if method == "weights":
        return x, y, {"sample_weight": len(y) / (2 * counts[y])}
    if method == "equal-count":
        rng = np.random.default_rng(seed)
        extra = [rng.choice(np.flatnonzero(y == c), counts.max() - counts[c]) for c in (0, 1)]
        order = rng.permutation(np.concatenate([np.arange(len(y)), *extra]))
        return x[order], y[order], {}
    return x, y, {}


def measure(template, x, y, folds, method, seed):
    rows = []
    for fold in range(5):
        valid = folds == fold
        xt, yt, opts = select_fit(x[~valid], y[~valid], method, seed + fold)
        estimator = clone(template).fit(xt, yt, **opts)
        p = score(estimator, x[valid])
        target = y[valid]
        t = threshold(target, p, CAP)
        recall = 0.0 if t is None else float(np.mean(p[target == 1] >= t))
        rows.append([recall, float(average_precision_score(target, p))])
    return {"recall": float(np.mean(rows, axis=0)[0]), "ap": float(np.mean(rows, axis=0)[1]),
            "folds": rows}


def best(scores):
    return max(scores, key=lambda row: (row["recall"], row["ap"]))


def prepared_train(frame, x, method):
    train = frame.split.eq("train").to_numpy()
    y = frame.label.to_numpy(dtype=int)
    xt, yt, options = select_fit(x[train], y[train], method, SEED)
    if method == "equal-count":
        index, _, _ = select_fit(np.flatnonzero(train), y[train], method, SEED)
        rest = np.flatnonzero(~train)
        all_rows = np.concatenate([index, rest])
        return frame.iloc[all_rows], x[all_rows], {}, (len(xt), int(yt.sum()))
    weights = {}
    if options:
        weights["sample_weight"] = options["sample_weight"]
    return frame, x, weights, (len(xt), int(yt.sum()))


def run(baseline, out):
    original, source = source_from_baseline(baseline)
    _, df, features = load(source)
    models = candidates()
    out.mkdir(parents=True, exist_ok=False)
    results = {"run_id": out.name, "base_run": original["run_id"], "split_hash": original["split_hash"],
               "revision": original["revision"], "seed": SEED,
               "code_ref": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
               "models": {}, "paired": {}}
    comparisons = {}
    for label, name, cols in [("B1-XGBoost", "E02", URL), ("B3-XGBoost", "E02", ALL),
                              ("B3-CatBoost", "S05", ALL)]:
        mask = np.ones(len(df), dtype=bool) if cols == URL else df.coverage.eq(62).to_numpy()
        frame = df[mask]
        x = features[mask]
        train = frame.split.eq("train").to_numpy()
        y = frame.label.to_numpy(dtype=int)[train]
        folds = frame.fold.to_numpy()[train]
        trials = []
        for params in param_grid(SEED):
            model = configure(models[name], params, SEED)
            trials.append({"params": params, **measure(model, x[train][:, cols], y, folds, "native", SEED)})
        chosen = best(trials)
        params = chosen["params"]
        model = configure(models[name], params, SEED)
        balance = [{"method": "native", **chosen}]
        for method in ("weights", "equal-count"):
            balance.append({"method": method, **measure(model, x[train][:, cols], y, folds, method, SEED)})
        selected = best(balance)
        method = selected["method"]
        sensitivity = {seed: measure(configure(models[name], params, seed),
                                     x[train][:, cols], y, folds, method, seed)
                       for seed in (2026, 2027)}
        fit_frame, fit_x, kwargs, support = prepared_train(frame, x, method)
        summary, p = fit(model, cols, fit_frame, fit_x, out, label, fit_params=kwargs)
        results["models"][label] = {"trials": trials, "balance": balance, "selected": selected,
                                     "other_seeds": sensitivity, "train_support": support,
                                     "validation": summary}
        comparisons[label] = (frame[frame.split.eq("validation")], p, summary.get("threshold"))
        print(label, params, method, flush=True)
        save(out / "run.json", results)
    frame, p, t = comparisons["B3-XGBoost"]
    cat_frame, cat_p, cat_t = comparisons["B3-CatBoost"]
    if not frame.snapshot_id.equals(cat_frame.snapshot_id):
        raise ValueError("Validation IDs diverged")
    if t is not None and cat_t is not None:
        results["paired"] = group_ci(frame.label.to_numpy(dtype=int),
                                      {"B3-XGBoost": p >= t, "B3-CatBoost": cat_p >= cat_t},
                                      frame.group_id.to_numpy(), 2000, SEED)
    save(out / "run.json", results)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("baseline", type=Path)
    cli.add_argument("out", type=Path)
    args = cli.parse_args()
    with threadpool_limits(limits=THREADS):
        run(args.baseline, args.out)
