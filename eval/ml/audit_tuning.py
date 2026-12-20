"""Check tuned bundle integrity and replay validation with B1 fallback."""
import argparse
import json
from pathlib import Path

import joblib
import numpy as np
from threadpoolctl import threadpool_limits

from eval.ml.audit_baseline import replay
from eval.ml.evaluate import metrics
from phisingml.training.ablation import source_from_baseline
from phisingml.training.train_baselines import THREADS, digest, load, save


def summary(y, p, predictions):
    counts = metrics(y, predictions.astype(float), .5)
    scores = metrics(y, p, .5)
    counts.pop("threshold")
    for name in ("pr_auc", "roc_auc", "brier", "ece"):
        counts[name] = scores[name]
    return counts


def audit(baseline, tuned):
    baseline_run, source = source_from_baseline(baseline)
    result = json.loads((tuned / "run.json").read_bytes())
    if result["split_hash"] != baseline_run["split_hash"]:
        raise ValueError("Wrong split")
    _, df, x = load(source)
    validation = df.split.eq("validation").to_numpy()
    x = x[validation]
    frame = df[validation]
    labels = frame.label.to_numpy(dtype=int)
    paired = frame.coverage.eq(62).to_numpy()
    recovered = {}
    for name, entry in result["models"].items():
        expected = entry["validation"]
        path = tuned / (name + ".joblib")
        if digest(path) != expected["sha256"]:
            raise ValueError("Bundle was changed")
        bundle = joblib.load(path)
        select = np.ones(len(labels), dtype=bool) if name.startswith("B1-") else paired
        p = replay(bundle, x[select])
        t = bundle["threshold"]
        observed = metrics(labels[select], p, t)
        for key in ("tp", "fp", "tn", "fn"):
            if key in expected and observed[key] != expected[key]:
                raise ValueError(f"Different decisions for {name}")
        recovered[name] = p, t
    b1, t1 = recovered["B1-XGBoost"]
    routes = {}
    for name in ("B3-XGBoost", "B3-CatBoost"):
        b3, t3 = recovered[name]
        if t1 is None or t3 is None:
            routes[name] = {"status": "threshold unavailable"}
            continue
        p = b1.copy()
        p[paired] = b3
        predictions = p >= np.where(paired, t3, t1)
        routes[name] = {
            "all": summary(labels, p, predictions),
            "fallback": summary(labels[~paired], p[~paired], predictions[~paired])
            if (~paired).any() else {"n": 0},
        }
    save(tuned / "audit.json", {"bundles_reloaded": len(recovered), "routes": routes})
    print(json.dumps(routes, indent=2))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("baseline", type=Path)
    cli.add_argument("tuned", type=Path)
    args = cli.parse_args()
    with threadpool_limits(limits=THREADS):
        audit(args.baseline, args.tuned)
