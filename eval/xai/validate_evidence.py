"""Audit signed margins and a subset of verified locators on offline snapshots."""
import argparse
import json
from pathlib import Path
from time import perf_counter

import joblib
import numpy as np
import pyarrow.parquet as pq
from catboost import Pool
from selectolax.lexbor import LexborHTMLParser
from threadpoolctl import threadpool_limits
from urllib.parse import urlsplit
from xgboost import DMatrix

from eval.ml.audit_baseline import replay
from phisinglenai.features.extractor import snapshot_features
from phisinglenai.features.web import domain, normalize, resource_domain
from phisingml.datasets.import_sources import RAW, digest
from phisingml.training.ablation import source_from_baseline
from phisingml.training.train_baselines import THREADS, load, save


def locator(feature, url, html):
    url, host = normalize(url)
    parts = urlsplit(url)
    own, subdomain, _ = domain(host)
    direct = {
        "url_length": ("url", len(url)),
        "hostname_length": ("url.hostname", len(host)),
        "path_length": ("url.path", len(parts.path)),
        "path_depth": ("url.path", parts.path.count("/")),
        "query_length": ("url.query", len(parts.query)),
        "subdomain_count": ("url.hostname", subdomain.count(".") + 1 if subdomain else 0),
        "is_https": ("url.scheme", int(parts.scheme == "https")),
        "html_byte_size": ("snapshot.html", len(html.encode())),
    }
    if feature in direct:
        return direct[feature]
    selectors = {"external_link_ratio": ("a[href]", "href"),
                 "external_script_ratio": ("script[src]", "src"),
                 "external_img_ratio": ("img[src]", "src")}
    if feature in selectors:
        selector, attr = selectors[feature]
        nodes = LexborHTMLParser(html).css(selector)
        external = sum(resource_domain(n.attributes.get(attr) or "", own) not in ("", own)
                       for n in nodes)
        return selector, external / max(1, len(nodes))
    return None


def file_cases(frame, cases, hashes):
    result = {}
    for shard, members in frame.loc[sorted(cases)].groupby("shard"):
        path = RAW / shard
        if digest(path) != hashes[shard]:
            raise ValueError("Snapshot file changed")
        pending = dict(zip(members.row_num, members.index))
        offset = 0
        for batch in pq.ParquetFile(path).iter_batches(32, columns=["sha256", "url", "html"]):
            for row in list(pending):
                if offset <= row < offset + len(batch):
                    case = pending.pop(row)
                    snapshot = batch.slice(row - offset, 1).to_pylist()[0]
                    if snapshot["sha256"] != frame.snapshot_id.iat[case]:
                        raise ValueError("Wrong snapshot")
                    result[case] = snapshot
            if not pending:
                break
            offset += len(batch)
    if result.keys() != cases:
        raise ValueError("Audit snapshots missing")
    return result


def contributions(model, features):
    if model.__class__.__name__ == "CatBoostClassifier":
        terms = model.get_feature_importance(Pool(features), type="ShapValues", thread_count=THREADS)
        margin = model.predict(features, prediction_type="RawFormulaVal", thread_count=THREADS)
    else:
        data = DMatrix(features, nthread=THREADS)
        booster = model.get_booster()
        terms = booster.predict(data, pred_contribs=True)
        margin = booster.predict(data, output_margin=True)
    np.testing.assert_allclose(terms.sum(axis=1), margin, atol=.001, rtol=0)
    return terms, float(np.abs(terms.sum(axis=1) - margin).max())


def audit(baseline, output):
    run, source = source_from_baseline(baseline)
    meta, frame, x = load(source)
    select = frame.split.eq("validation") & frame.coverage.eq(62)
    frame = frame[select].reset_index(drop=True)
    x = x[select.to_numpy()]
    challenger = json.loads((baseline / "challenger/run.json").read_bytes())
    choices = {
        "E03": (baseline / "E03.joblib", run["validation"]["E03"]),
        challenger["name"]: (baseline / "challenger" / (challenger["name"] + ".joblib"),
                              challenger["validation"]),
    }
    report = {"baseline": run["run_id"], "split_hash": run["split_hash"], "models": {}}
    for name, (path, result) in choices.items():
        if digest(path) != result["sha256"]:
            raise ValueError("Model file changed")
        bundle = joblib.load(path)
        features = x[:, bundle["columns"]]
        terms, max_error = contributions(bundle["model"], features)
        repeated, _ = contributions(bundle["model"], features[:8])
        np.testing.assert_allclose(terms[:8], repeated, atol=1e-6, rtol=0)
        predicted = replay(bundle, x) >= bundle["threshold"]
        labels = frame.label.to_numpy().astype(bool)
        cases = {}
        for label, truth, positive in [("TP", True, True), ("FP", False, True),
                                       ("TN", False, False), ("FN", True, False)]:
            indices = np.flatnonzero((labels == truth) & (predicted == positive))[:5]
            cases.update(dict.fromkeys(map(int, indices), label))
        snapshots = file_cases(frame, set(cases), meta["hashes"])
        evidence = []
        times = []
        for i, snapshot in snapshots.items():
            start = perf_counter()
            url, html = snapshot["url"], snapshot["html"]
            values, reason = snapshot_features(url, html)
            if reason:
                raise ValueError("Unexpected fallback")
            np.testing.assert_allclose(
                list(values.values()), x[i], atol=1e-6, rtol=1e-6
            )
            top = np.argsort(-np.abs(terms[i, :-1]), kind="stable")[:5]
            remainder = float(terms[i, :-1].sum() - terms[i, top].sum())
            np.testing.assert_allclose(
                terms[i, -1] + remainder + terms[i, top].sum(), terms[i].sum(), atol=1e-5
            )
            for j in top:
                feature = bundle["names"][j]
                located = locator(feature, url, html)
                if located:
                    np.testing.assert_allclose(located[1], values[feature], atol=1e-6, rtol=1e-6)
                evidence.append({
                    "case": cases[i], "feature": feature,
                    "locator": located[0] if located else None,
                    "direction": int(np.sign(terms[i, j])),
                })
            replay(bundle, x[i:i+1])
            times.append((perf_counter()-start)*1000)
        report["models"][name] = {
            "sha256": result["sha256"], "shap_rows": len(x), "max_additivity_error": max_error,
            "case_counts": {k: list(cases.values()).count(k) for k in ("TP", "FP", "TN", "FN")},
            "locators_verified": sum(item["locator"] is not None for item in evidence),
            "rows": evidence, "offline_p95_ms": float(np.quantile(times, .95)),
        }
    save(output, report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with threadpool_limits(limits=THREADS):
        audit(args.baseline, args.output)
