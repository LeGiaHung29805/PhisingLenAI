"""Validation metrics. No test threshold fitting."""
import numpy as np
from sklearn.metrics import (average_precision_score, brier_score_loss,
                             confusion_matrix, f1_score, roc_auc_score, roc_curve)


def threshold(y, p, cap):
    if set(np.unique(y)) != {0, 1}:
        raise ValueError("Two classes required")
    fpr, tpr, levels = roc_curve(y, p, drop_intermediate=False)
    ok = np.flatnonzero((fpr <= cap) & (tpr > 0))
    if not len(ok):
        return None
    # ROC points are ordered by increasing FPR and decreasing threshold.
    return float(levels[ok[np.argmax(tpr[ok])]])


def metrics(y, p, t):
    if t is None:
        return {"status": "no feasible operating point"}
    y = np.asarray(y)
    pred = p >= t
    tn, fp, fn, tp = map(int, confusion_matrix(y, pred, labels=[0,1]).ravel())
    bins = np.minimum((p*10).astype(int), 9)
    ece = sum(abs((y[bins==k] - p[bins==k]).sum()) for k in range(10))/len(y)
    both = len(np.unique(y)) == 2
    return dict(n=len(y), tp=tp, fp=fp, tn=tn, fn=fn, threshold=float(t),
                recall=tp/(tp+fn) if tp+fn else None,
                precision=tp/(tp+fp) if tp+fp else None, fpr=fp/(fp+tn) if fp+tn else None,
                macro_f1=float(f1_score(y,pred,average="macro")) if both else None,
                pr_auc=float(average_precision_score(y,p)) if both else None,
                roc_auc=float(roc_auc_score(y,p)) if both else None,
                ece=float(ece), brier=float(brier_score_loss(y,p)))


def group_ci(y, predictions, groups, count, seed):
    # Paired resampling of groups with replacement for fixed validation thresholds.
    _, inv = np.unique(groups, return_inverse=True)
    n = int(inv.max())+1
    block = np.stack([np.bincount(inv*4+2*y.astype(int)+pred, minlength=n*4).reshape(n,4)
                      for pred in predictions.values()],axis=1)
    rng = np.random.default_rng(seed)
    draws = np.empty((count, len(predictions), 3))
    for i in range(count):
        tn, fp, fn, tp = block[rng.integers(0,n,n)].sum(0).T
        with np.errstate(invalid="ignore"):
            has_both = ((tp + fn) > 0) & ((tn + fp) > 0)
            draws[i] = np.stack([tp/(tp+fn), fp/(tn+fp),
                                 np.where(has_both, tp/(2*tp+fp+fn)+tn/(2*tn+fp+fn),
                                          np.nan)],axis=1)
    result = {}
    def interval(values):
        finite = values[np.isfinite(values)]
        return np.quantile(finite, [.025, .975]).tolist() if len(finite) else [None, None]

    for j, name in enumerate(predictions):
        sample = draws[:,j]
        result[name] = {metric: interval(sample[:, i])
                        for i, metric in enumerate(("recall", "fpr", "macro_f1"))}
        result[name]["invalid"] = int((~np.isfinite(sample)).any(axis=1).sum())
        if j:
            result[name]["delta_vs_first_macro_f1"] = interval(sample[:, 2] - draws[:, 0, 2])
    return result
