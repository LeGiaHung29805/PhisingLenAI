"""CPU transfer diagnostic. No model selection on the author's validation split."""
import hashlib
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from scipy.sparse import hstack, load_npz
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC
from threadpoolctl import threadpool_limits

from eval.ml.evaluate import metrics
from phisingml.training.scale_011 import fit, margins
from phisingml.training.kaggle_005 import choose

LOCK = {}
MODEL = "e86fdb2d5ddf0805ee4582644ac9d69d9f37208b766aca40c4da3dfba1993724"
THRESHOLD = 0.5929289009159101


def checked(name, expected):
    path, = Path("/kaggle/input").rglob(name)
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(name)
    return path


def run():
    start = time.monotonic()
    files = {n:checked(n, h) for n,h in LOCK["hashes"].items()}
    keys = np.load(files["vn012-keys.npz"])
    y, split, groups = keys["labels"], keys["splits"], keys["groups"]
    assert set(split) == {"train", "calibration", "operating", "challenge"}
    assert pd.Series(split).groupby(groups).nunique().max() == 1
    train, cal, op, challenge = [split == k for k in ("train", "calibration", "operating", "challenge")]
    matrices = np.load(files["schemes012.npz"])
    lex = load_npz(files["vn012.npz"])
    scheme = matrices["scheme"]
    assert set(scheme) <= {"http", "https", "missing", "mixed"}
    base, calibration, threshold = joblib.load(checked("candidate011.joblib", MODEL))
    assert threshold == THRESHOLD
    ix = np.flatnonzero(train)[:100]
    assert np.isfinite(margins(base, lex[ix], matrices["http"][ix])).all()
    scores = {}
    for assumed in ("http", "https"):
        num = matrices[assumed].copy()
        for known in ("http","https"):
            num[scheme == known] = matrices[known][scheme == known]
        scores[assumed] = calibration.predict_proba(margins(base, lex, num))[:, 1]
    neutral = np.delete(matrices["http"], LOCK["scheme_column"], axis=1)
    local = fit(lex[train], neutral[train], y[train])
    z = margins(local, lex, neutral)
    augmented = np.column_stack([z, (scores["http"]+scores["https"])/2])
    rows = []
    def record(tag, mask, part, p, t):
        m = metrics(y[mask], p[mask], t)
        rows.append(dict(run="012", model=tag, split=part, device="CPU", seed=42,
                         revision=LOCK["revision"], split_hash=LOCK["hashes"]["vn012-keys.npz"],
                         groups=len(np.unique(groups[mask])), sklearn=sklearn.__version__, **m))
        print(tag, part, m, flush=True)

    locked = []
    for tag, features in [("vn-local", z), ("vn-transfer", augmented)]:
        platt = LogisticRegression(C=10, max_iter=2000).fit(features[cal], y[cal])
        p = platt.predict_proba(features)[:, 1]
        t = choose(y[op], p[op], (3*int((y[op]==0).sum())-1)//200)
        locked.append((tag, platt, t, p))
        record(tag, op, "operating", p, t)
    joblib.dump((local, [(tag, platt, t) for tag,platt,t,_ in locked], MODEL), "research012.joblib")
    for tag, _, t, p in locked:
        record(tag, challenge, "challenge", p, t)
    for assumed, p in scores.items():
        record("011-"+assumed, challenge, "challenge", p, threshold)
    original = challenge & np.isin(scheme, ["http", "https"])
    if original.any():
        record("011-original", original, "known-only", scores["http"], threshold)
    with Path("research012.joblib").open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    elapsed = time.monotonic()-start
    print("seconds", elapsed)
    pd.DataFrame(rows).assign(seconds=elapsed, artifact_sha256=digest,
                              base_sha256=MODEL).to_csv("metrics-012.csv", index=False)


if __name__ == "__main__":
    with threadpool_limits(1):
        run()
