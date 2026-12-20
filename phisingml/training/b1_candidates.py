"""Shared B1 selection, strict FPR thresholds and offline URL inputs."""
from pathlib import Path
from urllib.parse import urlsplit

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import average_precision_score, roc_curve

from phisinglenai.features.web import normalize
from phisingml.datasets.import_sources import RAW, digest
from phisingml.training.train_baselines import candidates, score

FPR_LIMIT = 0.02
RECALL_TARGET = 0.80


def strict_threshold(y, p, *, extra_fp=0, all_negative=None):
    negative = int((y == 0).sum())
    if not negative or not (y == 1).any():
        raise ValueError("Both classes are required")
    denominator = negative if all_negative is None else all_negative
    fpr, recall, thresholds = roc_curve(y, p, drop_intermediate=False)
    fp = np.rint(fpr * negative).astype(int) + extra_fp
    admissible = np.flatnonzero((50 * fp < denominator) & (recall > 0))
    if not len(admissible):
        return None
    return float(thresholds[admissible[np.argmax(recall[admissible])]])


def url_text(url):
    canonical, host = normalize(url)
    path = urlsplit(canonical).path
    return host + " " + path


def input_frame(x, urls):
    frame = pd.DataFrame(x)
    frame.columns = [f"a{i:02d}" for i in range(x.shape[1])]
    if urls is not None:
        frame["text"] = [url_text(url) for url in urls]
    return frame


def url_candidates(names):
    estimators = candidates()
    numeric = [c for c in names if c != "text"]
    lexical = ColumnTransformer([
        ("ngrams", TfidfVectorizer(analyzer="char", ngram_range=(3, 5), min_df=3,
                                   max_features=75_000, sublinear_tf=True), "text"),
        ("numeric", StandardScaler(with_mean=False), numeric),
    ])
    numeric_choices = {
        "XGBoost": estimators["E02"].set_params(max_depth=7, n_estimators=220, learning_rate=.075),
        "LightGBM": estimators["S04"],
        "CatBoost": estimators["S05"],
    }
    models = {name: make_pipeline(
        ColumnTransformer([("numeric", "passthrough", numeric)]), estimator
    ) for name, estimator in numeric_choices.items()}
    models["URL n-grams + numeric"] = make_pipeline(
        lexical, LogisticRegression(C=5., max_iter=1500)
    )
    return models


def select_candidate(x, y, folds):
    table = {}
    models = url_candidates(x.columns)
    for name, estimator in models.items():
        recall, ap = [], []
        for fold in np.unique(folds):
            keep = folds == fold
            model = clone(estimator).fit(x[~keep], y[~keep])
            p = score(model, x[keep])
            target = y[keep]
            t = strict_threshold(target, p)
            recall.append(float((p[target == 1] >= t).mean()) if t is not None else 0.)
            ap.append(float(average_precision_score(target, p)))
        table[name] = {"recall": float(np.mean(recall)), "ap": float(np.mean(ap)),
                       "fold_recalls": recall}
        print(name, table[name]["recall"], table[name]["ap"], flush=True)
    best = max(table, key=lambda n: (table[n]["recall"], table[n]["ap"]))
    return best, models[best], table


def urls_from_shards(frame, hashes):
    """Read URLs only from named train shards, checking SHA and row identity."""
    found = {}
    for shard, rows in frame.groupby("shard"):
        if not shard.startswith("train-") or shard not in hashes:
            raise ValueError("Unexpected source shard")
        path = RAW / shard
        if digest(path) != hashes[shard]:
            raise ValueError("URL source changed")
        table = pq.read_table(path, columns=["sha256", "url"])
        for idx, row_num, snapshot_id in zip(rows.index, rows.row_num, rows.snapshot_id):
            if table["sha256"][int(row_num)].as_py() != snapshot_id:
                raise ValueError("URL ID mismatch")
            found[idx] = table["url"][int(row_num)].as_py()
    return [found[idx] for idx in frame.index]
