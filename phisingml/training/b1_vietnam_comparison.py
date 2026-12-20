"""Compare B1 Vietnam candidates and official benign challenge URLs in development."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from threadpoolctl import threadpool_limits

from eval.ml.g2_calibration import trustworthy_bundle
from phisinglenai.features.web import url_features
from phisingml.training.ablation import source_from_baseline
from phisingml.training.b1_candidates import input_frame, select_candidate, strict_threshold
from phisingml.training.b1_recall_fpr import apply, outcome, raw_for_calibration
from phisingml.training.train_baselines import THREADS, digest, save
from phisingml.training.vietnam_development import DOI, neutral_url, prob, read_development, vector

FIXTURES = [Path("phisingml/datasets") / p for p in
            ("vietnam_hard_negatives.json", "vietnam_hard_negatives_extra.json")]


def group_folds(frame, n=5):
    cv = StratifiedGroupKFold(n_splits=n, shuffle=True, random_state=42)
    y = frame.label.to_numpy(dtype=int)
    return [val for _, val in cv.split(frame, y, frame.group)]


def new_challenges(known, local, international, intl_threshold, vietnam, vn_threshold):
    cases = []
    for fixture in FIXTURES:
        for row in json.loads(fixture.read_bytes()):
            url, group = neutral_url(row["url"])
            is_independent = group not in known and group not in local
            intl = apply(international, input_frame(np.array([url_features(row["url"])]), [row["url"]]))
            vn = apply(vietnam, input_frame(vector(url).reshape(1,-1), [url]))
            cases.append({"id": row["id"], "domain": group, "independent": is_independent,
                          "international_alarm": bool(intl[0] >= intl_threshold) if intl_threshold is not None else None,
                          "vietnam_alarm": bool(vn[0] >= vn_threshold) if vn_threshold is not None else None})
    independent = [row for row in cases if row["independent"]]
    return {"n": len(independent), "domains": len({r["domain"] for r in independent}),
            "international_fp": sum(r["international_alarm"] is True for r in independent),
            "vietnam_fp": sum(r["vietnam_alarm"] is True for r in independent), "cases": cases}


def development(archive, baseline):
    br, source = source_from_baseline(baseline)
    manifest = json.loads((source / "manifest.json").read_bytes())
    cache = Path("data/processed") / br["revision"][:12] / source.parent.name
    known = set()
    for name in manifest["hashes"]:
        known.update(pd.read_parquet(cache / name, columns=["domain"]).domain)
    frame, exclusions = read_development(archive, known)
    return frame, exclusions, known


def run(archive, baseline, intl_result, previous, out):
    frame, exclusions, known = development(archive, baseline)
    # Same deterministic domain split as the previous Vietnam run.
    fit_pool = np.flatnonzero(frame.part.eq("train"))
    check_pool = np.flatnonzero(frame.part.eq("val"))
    train_folds = group_folds(frame.iloc[fit_pool])
    fit = fit_pool[np.concatenate(train_folds[2:])]
    cal, operating = (fit_pool[train_folds[i]] for i in (0, 1))
    y = frame.label.to_numpy(dtype=int)
    raw = np.array([vector(url) for url in frame.url])
    x = input_frame(raw, frame.url.tolist())
    inner = np.empty(len(fit), dtype=int)
    for i, positions in enumerate(group_folds(frame.iloc[fit])):
        inner[positions] = i
    selected, model, cv = select_candidate(x.iloc[fit], y[fit], inner)
    model.fit(x.iloc[fit], y[fit])
    calibrator = LogisticRegression(alpha=1e-4, max_iter=2000).fit(
        raw_for_calibration(model, x.iloc[cal]), y[cal])
    bundle = {"model": model, "calibration": calibrator, "status": "RESEARCH_ONLY"}
    p = apply(bundle, x.iloc[operating])
    threshold = strict_threshold(y[operating], p)
    prev_info = json.loads((previous / "run.json").read_bytes())
    prev = trustworthy_bundle(previous / "B1-vn-neutral.joblib", prev_info["bundle_sha256"])
    old_score = prob(prev["calibration"], prev["model"].predict_proba(raw[check_pool])[:, 1])
    intl_info = json.loads((intl_result / "run.json").read_bytes())
    intl = trustworthy_bundle(intl_result / "candidate.joblib", intl_info["bundle_sha256"])
    report = {
        "code": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "doi": DOI, "archive_sha256": digest(archive), "selected": selected, "cv": cv,
        "split_sha256": hashlib.sha256(json.dumps(
            {k: frame.iloc[v].group.tolist() for k, v in
             (("fit", fit), ("calibration", cal), ("operating", operating),
              ("validation", check_pool))}, sort_keys=True).encode()).hexdigest(),
        "exclusions": exclusions,
        "operating": outcome(y[operating], p, threshold),
        "existing_dev_validation": outcome(y[check_pool], apply(bundle, x.iloc[check_pool]), threshold),
        "previous_dev_validation": outcome(y[check_pool], old_score, prev["threshold"]),
        "official_negatives": new_challenges(
            known, set(frame.group), intl, intl_info["locked_thresholds"]["candidate_B1"],
            bundle, threshold),
    }
    out.mkdir(parents=True, exist_ok=False)
    joblib.dump({**bundle, "threshold": threshold}, out / "candidate-vn.joblib", compress=3)
    report["bundle_sha256"] = digest(out / "candidate-vn.joblib")
    save(out / "run.json", report)
    print(json.dumps(report, indent=2))


def followup_audit(archive, baseline, intl_result, out):
    frame, _, known = development(archive, baseline)
    intl_info = json.loads((intl_result / "run.json").read_bytes())
    vn_info = json.loads((out / "run.json").read_bytes())
    intl = trustworthy_bundle(intl_result / "candidate.joblib", intl_info["bundle_sha256"])
    vn = trustworthy_bundle(out / "candidate-vn.joblib", vn_info["bundle_sha256"])
    report = new_challenges(
        known, set(frame.group), intl, intl_info["locked_thresholds"]["candidate_B1"],
        vn, vn["threshold"],
    )
    report["fixture_sha256"] = {p.name: digest(p) for p in FIXTURES}
    save(out / "official-negatives-expanded.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for item in ("archive", "baseline", "international", "previous", "output"):
        cli.add_argument(item, type=Path)
    cli.add_argument("--audit-only", action="store_true")
    args = cli.parse_args()
    with threadpool_limits(limits=THREADS):
        if args.audit_only:
            followup_audit(args.archive, args.baseline, args.international, args.output)
        else:
            run(args.archive, args.baseline, args.international, args.previous, args.output)
