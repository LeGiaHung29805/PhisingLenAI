"""Compare B1 calibrators in development and score official benign challenge URLs."""
import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss
from sklearn.model_selection import StratifiedGroupKFold
from threadpoolctl import threadpool_limits

from eval.ml.audit_baseline import replay
from eval.ml.evaluate import metrics, threshold
from phisinglenai.features.web import url_features
from phisingml.training.ablation import source_from_baseline
from phisingml.training.train_baselines import CAP, THREADS, digest, load, save, score
from phisingml.training.vietnam_development import neutral_url, prob, read_development, vector

FIXTURE = Path("phisingml/datasets/vietnam_hard_negatives.json")


def logistic_input(raw):
    raw = np.clip(raw.astype(float), 1e-7, 1-1e-7)
    return np.log(raw/(1-raw)).reshape(-1, 1)


def calibrate(method, raw, y):
    if method == "platt":
        model = LogisticRegression(alpha=1e-4, max_iter=2000).fit(logistic_input(raw), y)
        return lambda s: model.predict_proba(logistic_input(s))[:, 1]
    model = IsotonicRegression(out_of_bounds="clip").fit(raw, y)
    return model.predict


def trustworthy_bundle(path, sha):
    if digest(path) != sha:
        raise ValueError("Unexpected bundle checksum")
    return joblib.load(path)


def calibration_report(model, x, frame):
    held = frame.split.eq("validation").to_numpy()
    cal = frame.split.eq("calibration").to_numpy()
    raw_cal = score(model, x[cal, :28])
    raw_val = score(model, x[held, :28])
    y = frame.label.to_numpy(dtype=int)
    folds = tuple(StratifiedGroupKFold(5, shuffle=True, random_state=42).split(
        raw_cal, y[cal], frame.group_id.to_numpy()[cal]
    ))
    summary = {}
    for name in ("platt", "isotonic"):
        losses = []
        for train, val in folds:
            predict = calibrate(name, raw_cal[train], y[cal][train])
            losses.append(float(brier_score_loss(y[cal][val], predict(raw_cal[val]))))
        p = calibrate(name, raw_cal, y[cal])(raw_val)
        operating = threshold(y[held], p, CAP)
        summary[name] = {"calibration_cv_brier": float(np.mean(losses)),
                         "validation": metrics(y[held], p, operating)}
    winner = min(summary, key=lambda k: summary[k]["calibration_cv_brier"])
    return {"cv_selected": winner, "results": summary}


def run(archive, baseline, tuning, vietnam):
    br, source = source_from_baseline(baseline)
    meta, frame, x = load(source)
    tuned = json.loads((tuning / "run.json").read_bytes())
    local = json.loads((vietnam / "run.json").read_bytes())
    if tuned["split_hash"] != br["split_hash"] or local["base_run"] != br["run_id"]:
        raise ValueError("Run provenance mismatch")
    b1 = trustworthy_bundle(tuning / "B1-XGBoost.joblib",
                            tuned["models"]["B1-XGBoost"]["validation"]["sha256"])
    vn = trustworthy_bundle(vietnam / "B1-vn-neutral.joblib", local["bundle_sha256"])
    fixtures = json.loads(FIXTURE.read_bytes())
    cache = Path("data/processed") / br["revision"][:12] / source.parent.name
    seen = set()
    for name in meta["hashes"]:
        seen.update(pd.read_parquet(cache / name, columns=["domain"]).domain)
    local_dev, _ = read_development(archive, seen)
    vn_fit_pool = set(local_dev.loc[local_dev.part.eq("train"), "group"])
    cases = []
    for fixture in fixtures:
        url = fixture["url"]
        _, group = neutral_url(url)
        base_p = float(replay(b1, np.array([url_features(url)], dtype=np.float32))[0])
        vector_vn = vector(url).reshape(1, -1)
        local_p = float(prob(vn["calibration"], vn["model"].predict_proba(vector_vn)[:, 1])[0])
        cases.append({
            "id": fixture["id"], "domain": group,
            "overlaps_phresh": group in seen, "overlaps_phishvn_development": group in vn_fit_pool,
            "baseline_alarm": base_p >= b1["threshold"], "vn_alarm": local_p >= vn["threshold"],
        })
    independent = [row for row in cases if not row["overlaps_phresh"]
                   and not row["overlaps_phishvn_development"]]
    result = {
        "calibration": calibration_report(b1["model"], x, frame),
        "fixtures": cases, "independent_count": len(independent),
        "independent_domains": len({r["domain"] for r in independent}),
        "independent_baseline_alarms": sum(r["baseline_alarm"] for r in independent),
        "independent_vn_alarms": sum(r["vn_alarm"] for r in independent),
        "fixture_sha256": digest(FIXTURE),
    }
    save(vietnam / "gap-audit.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("archive", "baseline", "tuning", "vietnam"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    with threadpool_limits(limits=THREADS):
        run(args.archive, args.baseline, args.tuning, args.vietnam)
