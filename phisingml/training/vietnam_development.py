"""Protocol-neutral B1 experiment on PhishVN development partitions only."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
from urllib.parse import urlsplit, urlunsplit
from zipfile import ZipFile

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from threadpoolctl import threadpool_limits

from eval.ml.evaluate import group_ci, metrics, threshold
from eval.ml.evaluate_phishvn import ARCHIVE_SHA, DOI
from phisinglenai.features.schema import A
from phisinglenai.features.web import domain, normalize, url_features
from phisingml.training.ablation import source_from_baseline
from phisingml.training.train_baselines import CAP, THREADS, candidates, digest, save

SCHEMA = "B1-VN-neutral-v1"
SCHEME_INDEX = A.index("is_https")
COLUMNS = [i for i in range(len(A)) if i != SCHEME_INDEX]


def neutral_url(url):
    """Represent either recorded or unknown HTTP(S) transport the same way."""
    value = url.strip()
    if "://" not in value:
        value = "http://" + value
    normalized, host = normalize(value)
    parts = urlsplit(normalized)
    neutral = urlunsplit(("http", parts.netloc, parts.path, parts.query, ""))
    return neutral, domain(host)[0]


def vector(url):
    return np.asarray(url_features(neutral_url(url)[0]), dtype=np.float32)[COLUMNS]


def read_development(archive, seen_domains):
    if digest(archive) != ARCHIVE_SHA:
        raise ValueError("Unexpected PhishVN archive")
    counts = Counter()
    rows_by_url = {}
    with ZipFile(archive) as files:
        with io.TextIOWrapper(files.open("data/dataset_url.csv"), encoding="utf-8-sig") as stream:
            for row in csv.DictReader(stream):
                part = row["split"]
                if part not in {"train", "val"}:
                    continue
                if row["tier"] not in {"gold", "silver"} or row["is_llm"].lower() in ("true", "1"):
                    continue
                label = {"benign": 0, "phishing": 1}.get(row["label"])
                if label is None:
                    continue
                try:
                    url, group = neutral_url(row["url"])
                except ValueError:
                    counts["invalid_url"] += 1
                    continue
                if group in seen_domains:
                    counts["domain_overlap"] += 1
                    continue
                rows_by_url.setdefault(url, []).append((group, label, part))
    rows = []
    for url, records in sorted(rows_by_url.items()):
        if len(set(records)) != 1:
            counts["conflict"] += len(records)
            continue
        group, label, part = records[0]
        counts["duplicate"] += len(records) - 1
        rows.append((url, group, label, part))
    frame = pd.DataFrame(rows, columns=["url", "group", "label", "part"])
    shared = set(frame.loc[frame.part == "train", "group"]) & set(frame.loc[frame.part == "val", "group"])
    counts["cross_partition_domain"] = int(frame.group.isin(shared).sum())
    return frame[~frame.group.isin(shared)].reset_index(drop=True), dict(counts)


def prob(calibrator, raw):
    score = np.clip(raw.astype(float), 1e-7, 1 - 1e-7)
    logit = np.log(score / (1 - score))
    return calibrator.predict_proba(logit[:, None])[:, 1]


def run(archive, baseline, out):
    br, source = source_from_baseline(baseline)
    manifest = json.loads((source / "manifest.json").read_bytes())
    cache = Path("data/processed") / br["revision"][:12] / source.parent.name
    seen = set()
    for name in manifest["hashes"]:
        seen.update(pd.read_parquet(cache / name, columns=["domain"]).domain)
    frame, excluded = read_development(archive, seen)
    development = frame.part.eq("train").to_numpy()
    external = frame.part.eq("val").to_numpy()
    x = np.asarray([vector(url) for url in frame.url])
    y = frame.label.to_numpy(dtype=int)
    groups = frame.group.to_numpy()
    train_indexes = np.flatnonzero(development)
    splitter = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    held = [b for _, b in splitter.split(x[development], y[development], groups[development])]
    fit = train_indexes[np.concatenate(held[2:])]
    calibration = train_indexes[held[0]]
    operating = train_indexes[held[1]]
    challenge = np.flatnonzero(external)
    partitions = {"fit": fit, "calibration": calibration, "operating": operating, "challenge": challenge}
    parts = {}
    for name, ix in partitions.items():
        if set(y[ix]) != {0, 1}:
            raise ValueError(f"Missing class in {name}")
        parts[name] = {"n": len(ix), "positive": int(y[ix].sum()), "domains": len(set(groups[ix]))}
    combined = {}
    for name, ix in partitions.items():
        for group in np.unique(groups[ix]):
            if group in combined:
                raise ValueError("Domain crosses partitions")
            combined[group] = name

    estimator = candidates()["E02"].fit(x[fit], y[fit])
    raw = estimator.predict_proba(x[calibration])[:, 1].astype(float).clip(1e-7, 1-1e-7)
    calibrator = LogisticRegression(alpha=1e-4, max_iter=2000).fit(
        np.log(raw / (1 - raw))[:, None], y[calibration]
    )
    p_operation = prob(calibrator, estimator.predict_proba(x[operating])[:, 1])
    chosen = threshold(y[operating], p_operation, CAP)
    p_challenge = prob(calibrator, estimator.predict_proba(x[challenge])[:, 1])
    confidence = metrics(y[challenge], p_challenge, .5)
    result = metrics(y[challenge], p_challenge, chosen)
    intervals = None
    if chosen is not None:
        intervals = group_ci(y[challenge], {"B1-VN": p_challenge >= chosen},
                             groups[challenge], 2000, 42)["B1-VN"]
    out.mkdir(parents=True, exist_ok=False)
    bundle = out / "B1-vn-neutral.joblib"
    joblib.dump({"model": estimator, "calibration": calibrator, "threshold": chosen,
                 "input_schema": SCHEMA, "features": [A[i] for i in COLUMNS],
                 "status": "RESEARCH_ONLY"}, bundle, compress=3)
    fingerprint = hashlib.sha256()
    for name, ix in partitions.items():
        for url, label in zip(frame.url.iloc[ix], y[ix]):
            fingerprint.update(json.dumps([name, url, int(label)]).encode() + bytes([10]))
    report = {"doi": DOI, "archive_sha256": ARCHIVE_SHA, "base_run": br["run_id"],
              "code": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
              "split_sha256": fingerprint.hexdigest(), "bundle_sha256": digest(bundle),
              "schema": SCHEMA, "excluded": excluded, "partitions": parts,
              "operating": metrics(y[operating], p_operation, chosen),
              "validation": result, "group_ci95": intervals,
              "probability_metrics": {k: confidence[k] for k in ("pr_auc", "roc_auc", "brier", "ece")}}
    save(out / "run.json", report)
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    with threadpool_limits(limits=THREADS):
        run(args.archive, args.baseline, args.out)
