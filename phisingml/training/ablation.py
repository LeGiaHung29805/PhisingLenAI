"""Paired ablations and permutation AP on the frozen train folds."""
import argparse
import json
import subprocess
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import average_precision_score
from threadpoolctl import threadpool_limits

from phisingml.training.compare_groups import J
from phisingml.training.train_baselines import (
    ALL, HTML, NAMES, THREADS, URL, candidates, cross_validate, digest, load, save, score,
)

CONSTANTS = [NAMES.index(name) for name in ("is_url_shortener", "is_free_hosting_platform")]
ARMS = {
    "full": ALL,
    "without_C": URL + HTML,
    "without_A_and_C": HTML,
    "without_B_and_C": URL,
    "without_J": [i for i in ALL if i not in J],
    **{f"without_{NAMES[c]}": [i for i in ALL if i != c] for c in CONSTANTS},
    "without_both": [i for i in ALL if i not in CONSTANTS],
}


def diagnostics(x):
    with np.errstate(divide="ignore", invalid="ignore"):
        rho = pd.DataFrame(x).corr(method="spearman").to_numpy()
    return {
        "missing": dict(zip(NAMES, (~np.isfinite(x)).mean(axis=0).tolist())),
        "constant": [NAMES[i] for i in np.flatnonzero(np.ptp(x, axis=0) == 0)],
        "identical": [[NAMES[i], NAMES[j]] for i, j in combinations(ALL, 2)
                      if np.array_equal(x[:, i], x[:, j])],
        "spearman": [[NAMES[i], NAMES[j], float(rho[i, j])]
                     for i, j in combinations(ALL, 2) if abs(rho[i, j]) >= .95],
    }


def permutation(estimator, x, y, folds):
    rng = np.random.default_rng(42)
    across_folds = []
    for fold in range(5):
        held = folds == fold
        model = clone(estimator).fit(x[~held], y[~held])
        subset, labels = x[held], y[held]
        reference = average_precision_score(labels, score(model, subset))
        drops = []
        for feature in ALL:
            shuffled = subset.copy()
            repeated = []
            for _ in range(3):
                shuffled[:, feature] = rng.permutation(subset[:, feature])
                repeated.append(reference - average_precision_score(labels, score(model, shuffled)))
            drops.append(float(np.mean(repeated)))
        across_folds.append(drops)
    return {
        NAMES[i]: {"mean_ap_drop": float(np.mean(drops)), "by_fold": list(drops)}
        for i, drops in enumerate(zip(*across_folds))
    }


def source_from_baseline(folder):
    run = json.loads((folder / "run.json").read_bytes())
    source = Path(run["source"].replace(chr(92), "/"))
    if digest(source / "manifest.json") != run["manifest"]:
        raise ValueError("Frozen dataset changed")
    return run, source


def run(folder, output):
    baseline, source = source_from_baseline(folder)
    _, frame, x = load(source)
    selected = frame.split.eq("train") & frame.coverage.eq(62)
    x = x[selected.to_numpy()]
    y = frame.loc[selected, "label"].to_numpy(dtype=int)
    folds = frame.loc[selected, "fold"].to_numpy()
    model_options = candidates()
    report = {
        "baseline": baseline["run_id"], "source": baseline["revision"],
        "split_hash": baseline["split_hash"], "seed": 42,
        "code_ref": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "fold_sizes": np.bincount(folds).tolist(),
        "arms": {k: [NAMES[i] for i in v] for k, v in ARMS.items()},
        "diagnostics": [diagnostics(x[folds != fold]) for fold in range(5)],
        "models": {},
    }
    output.mkdir(parents=True, exist_ok=False)
    for name in ("E02", "S05"):
        estimator = model_options[name]
        measured = {}
        for arm, cols in ARMS.items():
            _, result = cross_validate(estimator, x[:, cols], y, folds)
            measured[arm] = result
            print(name, arm, round(result["recall"], 5), flush=True)
        reference = np.array(measured["full"]["folds"])[:, 0]
        for row in measured.values():
            row["delta_recall_by_fold"] = (np.array(row["folds"])[:, 0] - reference).tolist()
        report["models"][name] = {
            "cv": measured,
            "permutation": permutation(estimator, x, y, folds),
        }
        save(output / "ablation.json", report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with threadpool_limits(limits=THREADS):
        run(args.baseline, args.output)
