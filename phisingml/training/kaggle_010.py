"""Read-only replay of private Kaggle 008 artifacts. No fitting or threshold search."""
import hashlib
import json
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from scipy.sparse import hstack, load_npz
from eval.ml.evaluate import metrics, group_ci

THRESHOLD = 0.6648725144289723
LOCK = {}  # supplied by stage_010


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def locate(name, digest=None):
    path, = Path("/kaggle/input").rglob(name)
    if digest and sha(path) != digest:
        raise ValueError("File mismatch: "+name)
    return path


def predict(bundle, trees, numeric, counts):
    keep, tf, scaler, model, platt, threshold = bundle
    if threshold != THRESHOLD or numeric.shape != (counts.shape[0], 28):
        raise ValueError("Wrong threshold or schema")
    lex = tf.transform(counts[:, keep])
    x = hstack([lex, np.clip(scaler.transform(numeric), -5, 5)*.12], format="csr")
    z = np.column_stack([model.decision_function(x), trees.predict_proba(numeric)[:, 1]])
    return platt.predict_proba(z)[:, 1]


def main():
    start = time.monotonic()
    blend, trees = [locate("intl-"+name+".joblib") for name in ("blend", "trees")]
    models = joblib.load(blend), joblib.load(trees)
    dev = pd.read_parquet(locate("phresh005.parquet", LOCK["phresh005.parquet"]))
    mask = dev.split.eq("validation").to_numpy()
    x = np.stack([v[:28] for v in dev.features[mask]])
    counts = load_npz(locate("intl.npz", LOCK["intl.npz"]))[mask]
    replay = metrics(dev.label[mask].to_numpy(), predict(*models, x, counts), THRESHOLD)
    print("Replay 008", replay, flush=True)
    if ([replay[k] for k in ("tp", "fp", "tn", "fn")] != [494, 17, 924, 119]
            or abs(replay["brier"] - 0.059469139132848445) > 1e-9):
        raise ValueError("008 replay failed")
    manifest = json.loads(locate("freeze010.json", LOCK["freeze010.json"]).read_bytes())
    paths = {name: locate(name, digest) for name, digest in manifest["files"].items()}
    keys = np.load(paths["confirm010-keys.npz"])
    y, groups = keys["labels"], keys["groups"]
    assert set(keys["splits"]) == {"confirmation"} and len(y) == manifest["n"]
    assert len(np.unique(groups)) == manifest["groups"] and y.sum() == manifest["positive"]
    p = predict(*models, np.load(paths["numeric010.npy"]), load_npz(paths["confirm010.npz"]))
    result = metrics(y, p, THRESHOLD)
    ci = group_ci(y, {"B1": (p >= THRESHOLD).astype(int)}, groups, 2000, 42)["B1"]
    row = dict(run="010", model="B1-008", device="CPU", split="confirmation",
               revision=manifest["revision"], split_hash=manifest["split_hash"],
               groups=manifest["groups"], seed=42, sklearn=sklearn.__version__,
               blend_sha=sha(blend), trees_sha=sha(trees), seconds=time.monotonic()-start,
               recall_low=ci["recall"][0], recall_high=ci["recall"][1],
               fpr_low=ci["fpr"][0], fpr_high=ci["fpr"][1], **result)
    pd.DataFrame([row]).to_csv("metrics-010.csv", index=False)
    print(row)


if __name__ == "__main__":
    main()
