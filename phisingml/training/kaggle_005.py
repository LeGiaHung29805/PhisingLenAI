"""Private Kaggle pilot. Prepend eval/ml/evaluate.py when staging the script."""
import hashlib
import json
from eval.ml.evaluate import metrics

DEVICE = "cuda"

def hardware():
    if DEVICE == "cpu":
        return "CPU"
    import torch
    return torch.cuda.get_device_name(0)

from pathlib import Path

import joblib
import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_curve


def fit(frame, width):
    x = np.stack([v[:width] for v in frame.features]).astype("float32")
    tr, cal, val = [frame.split.eq(s).to_numpy() for s in ("train", "calibration", "validation")]
    y = frame.label.to_numpy(dtype=int)
    depth, trees, rate = (7, 220, .075) if width <= 28 else (8, 150, .15)
    model = xgb.XGBClassifier(device=DEVICE, tree_method="hist", random_state=42,
                              n_estimators=trees, max_depth=depth, learning_rate=rate)
    model.fit(x[tr], y[tr])
    device = json.loads(model.get_booster().save_config())["learner"]["generic_param"]["device"]
    if not device.startswith(DEVICE):
        raise RuntimeError(device)
    print("XGBoost", width, device, flush=True)
    raw = model.get_booster().predict(xgb.DMatrix(x), output_margin=True)[:, None]
    platt = LogisticRegression(C=10000, max_iter=2000).fit(raw[cal], y[cal])
    joblib.dump((model, platt), f"research-{width}.joblib")
    return pd.Series(platt.predict_proba(raw[val])[:, 1], index=frame.index[val])


def choose(y, p, budget):
    fpr, recall, ts = roc_curve(y, p, drop_intermediate=False)
    ok = np.flatnonzero((np.rint(fpr * (y == 0).sum()) <= budget) & (recall > 0))
    if not len(ok):
        raise ValueError("No feasible threshold")
    return ts[ok[np.argmax(recall[ok])]]


def main():
    gpu = hardware()
    path, = Path("/kaggle/input").rglob("phresh005.parquet")
    info = json.loads(path.with_name("source.json").read_text())
    assert hashlib.sha256(path.read_bytes()).hexdigest() == info["sha256"] == "b2df0064f9d42a60ad432edaa629db6dd70e9a552631d25b57414cfa946e8988"
    df = pd.read_parquet(path)
    assert set(df.split) == {"train", "calibration", "validation"}
    assert df.groupby("group_id").split.nunique().max() == 1
    p = fit(df, 28)
    q = fit(df[df.coverage == 62], 62)
    y = df.loc[p.index, "label"]
    budget = ((y == 0).sum() - 1) // 50
    t = choose(y, p, budget)
    fallback = ~p.index.isin(q.index)
    remain = budget - ((p >= t) & fallback & (y == 0)).sum()
    u = choose(y.loc[q.index], q, remain)
    rows = []
    for name, prob, cut in [("B1", p, t), ("B3", q, u), ("B3+B1", q.reindex(p.index).fillna(p), np.where(fallback, t, u))]:
        labels = y.loc[prob.index].to_numpy()
        stats = metrics(labels, prob.to_numpy(), .5)
        decisions = metrics(labels, (prob.to_numpy() >= cut).astype(float), .5)
        for k in ("tp", "tn", "fp", "fn", "precision", "recall", "macro_f1", "fpr"):
            stats[k] = decisions[k]
        stats.pop("threshold")
        rows.append(dict(run="005", model=name, split="validation-selection", b1=t, b3=u,
                         gpu=gpu.replace("\n", " "), xgboost=xgb.__version__, seed=42, **info, **stats))
    pd.DataFrame(rows).to_csv("metrics-005.csv", index=False)
    print(rows)


def vietnam():
    path, = Path("/kaggle/input").rglob("vn005.parquet")
    info = json.loads(path.with_name("vn-source.json").read_text())
    assert hashlib.sha256(path.read_bytes()).hexdigest() == info["sha256"] == "527c6d8d1fe57fc930adc93593aa80c3801ceb6db3e0bcb6df265b33593710d7"
    df = pd.read_parquet(path)
    assert set(df.split) == {"train", "calibration", "operating", "challenge"}
    assert df.groupby("group_id").split.nunique().max() == 1
    p = fit(df.replace({"split": {"operating": "validation", "challenge": "validation"}}), 27)
    y = df.loc[p.index, "label"]
    op = df.loc[p.index, "split"].eq("operating")
    t = choose(y[op], p[op], ((y[op] == 0).sum() - 1) // 50)
    rows = []
    for name, mask in [("operating", op), ("challenge", ~op)]:
        stats = metrics(y[mask].to_numpy(), p[mask].to_numpy(), t)
        rows.append(dict(run="005", model="B1-VN", split=name, gpu=hardware(),
                         xgboost=xgb.__version__, seed=42, **info, **stats))
    pd.DataFrame(rows).to_csv("metrics-vn-005.csv", index=False)
    print(rows)

if __name__ == "__main__":
    main()
    vietnam()
