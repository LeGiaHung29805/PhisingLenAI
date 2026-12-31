"""Kaggle CPU reference for the two B1 paths. Never consumes test partitions."""
import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy.sparse import load_npz, hstack
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC
from threadpoolctl import threadpool_limits
from eval.ml.evaluate import metrics
from phisingml.training.kaggle_005 import choose

HASHES = {
    "intl-keys.npz": "d79c4d50c0ebb4a9a3463cf3753cf690822556118f8e52ae4c9366e97fee660b",
    "intl.npz": "e8564eb237557acac16a35be469af737a2539d78766816f3fcd59edfb60bc1df",
    "vn-keys.npz": "4ceff6c4c1fa58a7479fd4942b159df023201728f69b6f26a28d955655013c25",
    "vn.npz": "4fdc4af80a26cf1377873f41ebd948bfc174aaee9d42ee68c9fe890524c9da79",
    "phresh005.parquet": "b2df0064f9d42a60ad432edaa629db6dd70e9a552631d25b57414cfa946e8988",
    "vn005.parquet": "527c6d8d1fe57fc930adc93593aa80c3801ceb6db3e0bcb6df265b33593710d7",
}


def checked(name):
    path, = Path("/kaggle/input").rglob(name)
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[name]:
        raise ValueError(name)
    return path


def run(name, iteration="006"):
    vn = name == "vn"
    path = checked("vn005.parquet" if vn else "phresh005.parquet")
    meta = json.loads(path.with_name("vn-source.json" if vn else "source.json").read_text())
    df = pd.read_parquet(path)
    keys = np.load(checked(name+"-keys.npz"))
    for key, column in zip(("groups", "splits", "labels"), ("group_id", "split", "label")):
        assert np.array_equal(keys[key].astype(str), df[column].to_numpy().astype(str)), key
    assert df.groupby("group_id").split.nunique().max() == 1
    op = "operating" if vn else "validation"
    assert set(df.split) == ({"train", "calibration", op, "challenge"} if vn else {"train", "calibration", op})
    tr, cal, select = [df.split.eq(s).to_numpy() for s in ("train", "calibration", op)]
    y = df.label.to_numpy(dtype=int)
    counts = load_npz(checked(name+".npz"))
    keep = np.asarray((counts[tr] > 0).sum(axis=0)).ravel() >= 2
    counts = counts[:, keep]
    tf = TfidfTransformer(sublinear_tf=True).fit(counts[tr])
    lex = tf.transform(counts)
    num = np.stack([v[:27 if vn else 28] for v in df.features])
    scaler = StandardScaler().fit(num[tr])
    x = hstack([lex, np.clip(scaler.transform(num), -5, 5)*.12], format="csr")
    rows = []
    candidates = [("logistic", LogisticRegression(C=20, solver="liblinear", max_iter=500, random_state=42)),
                       ("svm", LinearSVC(C=1, dual=True, random_state=42, max_iter=4000))]
    if iteration == "007":
        candidates = [(f"svm-{c}", LinearSVC(C=c, dual=True, random_state=42, max_iter=5000))
                      for c in (.25, 2, 5)]
        x = hstack([lex, np.clip(scaler.transform(num), -4, 4)*.045], format="csr")
    if iteration in ("008", "009"):
        from sklearn.ensemble import ExtraTreesClassifier
        trees = ExtraTreesClassifier(n_estimators=400, random_state=42, n_jobs=2,
                                     min_samples_leaf=2).fit(num[tr], y[tr])
        tree_score = trees.predict_proba(num)[:, 1]
        joblib.dump(trees, name+"-trees.joblib")
        candidates = [("blend", LinearSVC(C=1, dual=True, random_state=42, max_iter=5000))]
    if iteration == "009":
        from catboost import CatBoostClassifier
        import catboost
        import sklearn
        print("CPU", catboost.__version__, sklearn.__version__, flush=True)
        cat = CatBoostClassifier(iterations=300, depth=6, learning_rate=.08, random_seed=42,
                                 task_type="CPU", thread_count=2, verbose=False,
                                 allow_writing_files=False).fit(num[tr], y[tr])
        cat_margin = cat.predict(num, prediction_type="RawFormulaVal")
        joblib.dump(cat, name+"-cat.joblib")
        candidates = [("svm-extra-cat", LinearSVC(C=1, dual=True, random_state=42, max_iter=5000))]
    for tag, model in candidates:
        model.fit(x[tr], y[tr])
        z = model.decision_function(x)[:, None]
        if iteration in ("008", "009"):
            z = np.column_stack([z, tree_score])
        if iteration == "009":
            z = np.column_stack([z, cat_margin])
        platt = LogisticRegression(C=10 if iteration == "009" else 10000).fit(z[cal], y[cal])
        p = platt.predict_proba(z)[:, 1]
        denominator = {"007": 100, "008": 80}.get(iteration, 50) if vn else 50
        negatives = int((y[select] == 0).sum())
        budget = (negatives-1)//denominator
        if vn and iteration == "009":
            budget = (3*negatives-1)//200  # strict 1.5% on operating only
        t = choose(y[select], p[select], budget)
        joblib.dump((keep, tf, scaler, model, platt, t), f"{name}-{tag}.joblib")
        for split in ([op, "challenge"] if vn else [op]):
            mask = df.split.eq(split).to_numpy()
            m = metrics(y[mask], p[mask], t)
            rows.append(dict(run=iteration, cohort=name, model=tag, split=split, device="CPU", seed=42,
                             revision=meta["revision"], split_hash=meta["split_hash"], **m))
            print(name, tag, split, m, flush=True)
    return rows


if __name__ == "__main__":
    with threadpool_limits(1):
        iteration = "006"
        pd.DataFrame(run("intl", iteration)+run("vn", iteration)).to_csv(f"metrics-{iteration}.csv", index=False)
