"""Fit B1 in development, then verify locked thresholds on unused train shards."""
import argparse
import json
from pathlib import Path
import subprocess

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits

from eval.ml.audit_baseline import replay
from eval.ml.evaluate import group_ci, metrics
from eval.ml.g2_calibration import trustworthy_bundle
from phisingml.training.ablation import source_from_baseline
from phisingml.training.b1_candidates import (
    input_frame, select_candidate, strict_threshold, urls_from_shards,
)
from phisingml.training.train_baselines import THREADS, digest, load, save, score


def numeric(frame):
    return np.stack([np.pad(v, (0, 62-len(v)), constant_values=np.nan)
                     for v in frame.features]).astype(np.float32)


def outcome(y, p, t):
    if t is None:
        return {"status": "no feasible threshold"}
    return result_from_decisions(y, p, p >= t, t)


def result_from_decisions(y, p, decisions, t):
    results = metrics(y, decisions.astype(float), .5)
    rank = metrics(y, p, .5)
    for key in ("pr_auc", "roc_auc", "ece", "brier"):
        results[key] = rank[key]
    results["threshold"] = t
    results["passes_recall_fpr"] = bool(5 * results["tp"] >= 4 * int(y.sum())
                                        and 50 * results["fp"] < int((y == 0).sum()))
    return results


def raw_for_calibration(model, inputs):
    values = score(model, inputs).astype(float)
    if hasattr(model, "decision_function"):
        return values[:, None]
    values = np.clip(values, 1e-7, 1-1e-7)
    return np.log(values / (1 - values))[:, None]


def apply(bundle, inputs):
    values = raw_for_calibration(bundle["model"], inputs)
    return bundle["calibration"].predict_proba(values)[:, 1]


def reference_models(baseline, tuned):
    base, _ = source_from_baseline(baseline)
    info = json.loads((tuned / "run.json").read_bytes())
    if info["split_hash"] != base["split_hash"]:
        raise ValueError("Wrong baseline split")
    return {
        name: trustworthy_bundle(tuned / (name + ".joblib"), info["models"][name]["validation"]["sha256"])
        for name in ("B1-XGBoost", "B3-CatBoost")
    }


def route_results(y, paired, b1, b3, first_t, third_t):
    if first_t is None or third_t is None:
        return {"status": "no feasible threshold"}, None
    p = b1.copy()
    p[paired] = b3
    predict = p >= np.where(paired, third_t, first_t)
    result = result_from_decisions(y, p, predict, {"B1": first_t, "B3": third_t})
    return result, predict


def desired_route(y, paired, b1, b3):
    threshold_b1 = strict_threshold(y, b1)
    if threshold_b1 is None:
        return {"B1": None, "B3": None}
    fallback_fp = int(((b1[~paired] >= threshold_b1) & (y[~paired] == 0)).sum())
    threshold_b3 = strict_threshold(y[paired], b3, extra_fp=fallback_fp,
                                    all_negative=int((y == 0).sum()))
    return {"B1": threshold_b1, "B3": threshold_b3}


def fit_run(baseline, tuned, output):
    old, source = source_from_baseline(baseline)
    meta, frame, x = load(source)
    url = urls_from_shards(frame, meta["hashes"])
    inputs = input_frame(x[:, :28], url)
    train, cal, val = [frame.split.eq(part).to_numpy() for part in ("train", "calibration", "validation")]
    y = frame.label.to_numpy(dtype=int)
    name, model, cv = select_candidate(inputs[train], y[train], frame.fold.to_numpy()[train])
    model.fit(inputs[train], y[train])
    calibrator = LogisticRegression(alpha=1e-4, max_iter=2000).fit(
        raw_for_calibration(model, inputs[cal]), y[cal])
    bundle = {"model": model, "calibration": calibrator, "status": "RESEARCH_ONLY"}
    val_y = y[val]
    paired = frame.coverage.eq(62).to_numpy()[val]
    reference = reference_models(baseline, tuned)
    base_b1 = replay(reference["B1-XGBoost"], x[val])
    p3 = replay(reference["B3-CatBoost"], x[val][paired])
    p1 = apply(bundle, inputs[val])
    base_route = desired_route(val_y, paired, base_b1, p3)
    chosen_route = desired_route(val_y, paired, p1, p3)
    settings = {
        "reference_original": {k: reference[name]["threshold"]
                               for k, name in [("B1","B1-XGBoost"), ("B3","B3-CatBoost")]},
        "reference_at_2pct": base_route, "candidate_at_2pct": chosen_route,
    }
    settings["candidate_B1"] = strict_threshold(val_y, p1)
    report = {"run_id": output.name, "code": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
              "base_run": old["run_id"], "split_sha256": old["split_hash"], "source_revision": old["revision"],
              "tuning_run": tuned.name, "selected": name, "cv": cv, "locked_thresholds": settings,
              "recall_target": .80, "fpr_strict_max": .02,
              "validation_for_selection": {"B1": outcome(val_y, p1, settings["candidate_B1"])}}
    for key in ("reference_original", "reference_at_2pct", "candidate_at_2pct"):
        values = p1 if key.startswith("candidate") else base_b1
        report["validation_for_selection"][key] = route_results(
            val_y, paired, values, p3, settings[key]["B1"], settings[key]["B3"]
        )[0]
    output.mkdir(parents=True, exist_ok=False)
    joblib.dump(bundle, output / "candidate.joblib", compress=3)
    report["bundle_sha256"] = digest(output / "candidate.joblib")
    save(output / "run.json", report)
    print(name, report["validation_for_selection"], flush=True)


def verify_run(baseline, tuned, output, cohort):
    record = json.loads((output / "run.json").read_bytes())
    if (output / "independent.json").exists():
        raise ValueError("Independent cohort was already evaluated for this run")
    old, _ = source_from_baseline(baseline)
    if record["split_sha256"] != old["split_hash"] or record["tuning_run"] != tuned.name:
        raise ValueError("Wrong development run")
    meta = json.loads((cohort / "manifest.json").read_bytes())
    path = cohort / "samples.parquet"
    if digest(path) != meta["samples_sha256"] or meta["revision"] != record["source_revision"]:
        raise ValueError("Validation manifest mismatch")
    frame = pd.read_parquet(path)
    x = numeric(frame)
    y = frame.label.to_numpy(dtype=int)
    paired = frame.coverage.eq(62).to_numpy()
    urls = urls_from_shards(frame, meta["shards"])
    bundle = trustworthy_bundle(output / "candidate.joblib", record["bundle_sha256"])
    p1 = apply(bundle, input_frame(x[:, :28], urls))
    reference = reference_models(baseline, tuned)
    b1 = replay(reference["B1-XGBoost"], x)
    b3 = replay(reference["B3-CatBoost"], x[paired])
    opts = record["locked_thresholds"]
    report = {"cohort_sha256": meta["samples_sha256"], "support": meta["counts"],
              "b3_coverage": int(paired.sum()), "fallback": int((~paired).sum()),
              "vietnamese_language_support": {"n": int(frame.lang.eq("vi").sum()),
                  "positive": int(frame.loc[frame.lang.eq("vi"), "label"].sum())},
              "rules": {"recall_at_least": .80, "fpr_strictly_below": .02},
              "results": {"B1_original": outcome(y, b1, reference["B1-XGBoost"]["threshold"]),
                          "B1_at_2pct": outcome(y, b1, opts["reference_at_2pct"]["B1"]),
                          "B1_candidate": outcome(y, p1, opts["candidate_B1"])}}
    predictions = {}
    for key in ("reference_original", "reference_at_2pct", "candidate_at_2pct"):
        p = p1 if key.startswith("candidate") else b1
        route, decision = route_results(y, paired, p, b3, opts[key]["B1"], opts[key]["B3"])
        report["results"][key] = route
        if decision is not None:
            predictions[key] = decision
    if predictions:
        report["intervals95"] = group_ci(y, predictions, frame.group_id.to_numpy(), 2000, 42)
    save(output / "independent.json", report)
    print(json.dumps(report, indent=2), flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("baseline", "tuned", "output"):
        cli.add_argument(key, type=Path)
    cli.add_argument("--verify", type=Path)
    args = cli.parse_args()
    with threadpool_limits(limits=THREADS):
        if args.verify is None:
            fit_run(args.baseline, args.tuned, args.output)
        else:
            verify_run(args.baseline, args.tuned, args.output, args.verify)
