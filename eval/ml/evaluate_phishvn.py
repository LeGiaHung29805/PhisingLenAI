"""External B1 transfer check on the public PhishVN development partition."""
import argparse
from collections import Counter
import csv
import io
import json
from pathlib import Path
from zipfile import ZipFile

import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from eval.ml.audit_baseline import replay
from eval.ml.evaluate import group_ci, metrics
from phisinglenai.features.web import domain, normalize, url_features
from phisingml.training.ablation import source_from_baseline
from phisingml.training.train_baselines import THREADS, digest, save

ARCHIVE_SHA = "308351e9d0c0fca13a81f2f63524a7dee08ccba6c775848d125b3da5525d0ab5"
DOI = "10.17632/b97hxbxtpd.4"


def run(archive, baseline, tuned, assume_scheme=None):
    if digest(archive) != ARCHIVE_SHA:
        raise ValueError("Unexpected PhishVN archive")
    baseline_run, source = source_from_baseline(baseline)
    tuning = json.loads((tuned / "run.json").read_bytes())
    if tuning["split_hash"] != baseline_run["split_hash"]:
        raise ValueError("Wrong tuning split")
    manifest = json.loads((source / "manifest.json").read_bytes())
    taken = set()
    # Include excluded development rows via the extracted identity tables.
    keys_dir = Path("data/processed") / baseline_run["revision"][:12] / source.parent.name
    for name in manifest["hashes"]:
        file = keys_dir / name
        taken.update(pd.read_parquet(file, columns=["domain"]).domain)
    categories = Counter()
    accepted = {}
    with ZipFile(archive) as zip_file:
        with io.TextIOWrapper(zip_file.open("data/dataset_url.csv"), encoding="utf-8-sig") as stream:
            for row in csv.DictReader(stream):
                if row["split"] not in ("train", "val"):
                    continue
                if row["tier"] not in ("gold", "silver"):
                    categories["bronze"] += 1
                    continue
                if row["is_llm"].lower() in ("true", "1"):
                    categories["synthetic"] += 1
                    continue
                original = row["url"]
                if assume_scheme and "://" not in original:
                    original = f"{assume_scheme}://{original}"
                    categories["scheme_assumed_" + row["label"]] += 1
                try:
                    url, host = normalize(original)
                except ValueError:
                    categories["invalid_url_" + row["label"]] += 1
                    continue
                group = domain(host)[0]
                if group in taken:
                    categories["domain_overlap_" + row["label"]] += 1
                    continue
                label = {"benign": 0, "phishing": 1}.get(row["label"])
                if label is None:
                    categories["unknown_label"] += 1
                    continue
                if url in accepted:
                    if accepted[url] != (group, label):
                        raise ValueError("Inconsistent PhishVN labels")
                    categories["duplicate"] += 1
                accepted[url] = (group, label)
    if not accepted:
        raise ValueError("No usable rows")
    path = tuned / "B1-XGBoost.joblib"
    expected = tuning["models"]["B1-XGBoost"]["validation"]
    if digest(path) != expected["sha256"]:
        raise ValueError("Unexpected B1 bundle")
    bundle = joblib.load(path)
    x = np.array([url_features(url) for url in accepted], dtype=np.float32)
    pairs = list(accepted.values())
    y = np.array([label for _, label in pairs], dtype=int)
    groups = np.array([group for group, _ in pairs])
    p = replay(bundle, x)
    t = bundle["threshold"]
    if t is None:
        raise ValueError("Unavailable validation threshold")
    report = {"doi": DOI, "sha256": ARCHIVE_SHA, "threshold_source": tuning["run_id"],
              "partitions": ["train", "val"], "tiers": ["gold", "silver"],
              "assume_missing_scheme": assume_scheme,
              "positive": int(y.sum()), "negative": int((y == 0).sum()),
              "independent_domains": len(set(groups)), "filter_and_input_counts": dict(categories),
              "metrics": metrics(y, p, t),
              "ci95": group_ci(y, {"B1": p >= t}, groups, 2000, 42)["B1"]}
    suffix = "-assume-" + assume_scheme if assume_scheme else ""
    save(tuned / ("phishvn-development" + suffix + ".json"), report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("tuned", type=Path)
    parser.add_argument("--assume-missing-scheme", choices=["http", "https"])
    args = parser.parse_args()
    with threadpool_limits(limits=THREADS):
        run(args.archive, args.baseline, args.tuned, args.assume_missing_scheme)
