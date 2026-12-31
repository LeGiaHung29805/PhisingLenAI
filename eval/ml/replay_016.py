"""Offline reproduction of the 016 development pilot. No fitting or threshold selection."""
import argparse
import csv
import io
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import load_npz

from eval.ml.evaluate import group_ci, metrics
from phisinglenai.inference.bundle import Manifest, digest, encode, load
from scripts.pack_m5_016 import CALIBRATION, WEIGHTS

PILOT = {
    "phresh005.parquet": "b2df0064f9d42a60ad432edaa629db6dd70e9a552631d25b57414cfa946e8988",
    "intl.npz": "e8564eb237557acac16a35be469af737a2539d78766816f3fcd59edfb60bc1df",
    "intl-keys.npz": "d79c4d50c0ebb4a9a3463cf3753cf690822556118f8e52ae4c9366e97fee660b",
}
EXPECTED = {"B1": (490, 9, 932, 123), "B3": (501, 12, 920, 110),
            "fallback": (2, 0, 9, 0), "routed": (503, 12, 929, 110)}


def inputs(root):
    def checked(name):
        blob = (root / name).read_bytes()
        if digest(blob) != PILOT[name]:
            raise ValueError("Unexpected development data")
        return io.BytesIO(blob)

    dev = pd.read_parquet(checked("phresh005.parquet"))
    with np.load(checked("intl-keys.npz"), allow_pickle=False) as keys:
        for name, field in (("groups", "group_id"), ("splits", "split"), ("labels", "label")):
            if not np.array_equal(keys[name].astype(str), dev[field].to_numpy().astype(str)):
                raise ValueError("Mismatched development rows")
    if (not dev.split.isin(["train", "validation", "calibration"]).all()
            or dev.groupby("group_id").split.nunique().max() != 1):
        raise ValueError("Unapproved partition or group overlap")
    chosen = dev.split.eq("validation").to_numpy()
    validation = dev.loc[chosen]
    if validation.coverage.value_counts().to_dict() != {62: 1543, 28: 11}:
        raise ValueError("Unexpected pilot coverage")
    return validation, load_npz(checked("intl.npz"))[chosen]


def artifact(root, mode):
    raw = (root / f"run016-{mode}" / "manifest.json").read_bytes()
    manifest = Manifest.model_validate_json(raw)
    if (manifest.mode != mode or manifest.weights_sha256 != WEIGHTS[mode]
            or manifest.status != "RESEARCH_ONLY" or manifest.run_id != "016"):
        raise ValueError("Wrong model")
    return load(root, manifest.identity(digest(raw)), "replay")


def summarize(name, y, p, threshold, groups):
    predicted = p >= threshold
    scores = metrics(y, p, .5)
    # The mixed route has no common threshold. Compute decisions per row.
    tp, fp, tn, fn = (int(np.sum((y == actual) & (predicted == decision)))
                      for actual, decision in ((1, 1), (0, 1), (0, 0), (1, 0)))
    if (tp, fp, tn, fn) != EXPECTED[name]:
        raise ValueError(f"Decisions differ from 016 for {name}")
    ci = group_ci(y, {name: predicted}, groups, 2000, 42)[name]
    return dict(route=name, n=len(y),
                groups=len(np.unique(groups)), tp=tp, fp=fp, tn=tn, fn=fn,
                recall=tp/(tp+fn), fpr=fp/(fp+tn),
                recall_lo=ci["recall"][0], recall_hi=ci["recall"][1],
                fpr_lo=ci["fpr"][0], fpr_hi=ci["fpr"][1], invalid_draws=ci["invalid"],
                pr_auc=scores["pr_auc"], ece=scores["ece"], brier=scores["brier"],
                g2="UNCONFIRMED")


def replay(models, pilot):
    frame, lexical = inputs(pilot)
    a, b = artifact(models, "B1"), artifact(models, "B3")
    metadata = dict(B1=a.manifest.calibration.model_dump(), B3=b.manifest.calibration.model_dump(),
                    thresholds=dict(b1=a.manifest.threshold, b3=b.manifest.threshold))
    if digest(encode(metadata)) != CALIBRATION:
        raise ValueError("Incorrect calibration or operating point")
    y, groups = frame.label.to_numpy(dtype=int), frame.group_id.to_numpy()
    full = frame.coverage.eq(62).to_numpy()
    p = np.empty(len(frame))
    routed = np.empty(len(frame))
    for i, vector in enumerate(frame.features):
        x = np.asarray(vector, dtype=np.float32)
        if len(x) != (62 if full[i] else 28) or not np.isfinite(x).all():
            raise ValueError("Feature mismatch")
        p[i] = a.model.score_counts(lexical[i], x[:28], a.manifest.calibration)
        routed[i] = b.model.score(None, x, b.manifest.calibration) if full[i] else p[i]
    if not np.isfinite(p).all() or not np.isfinite(routed).all():
        raise ValueError("Unscored sample")
    thresholds = np.where(full, b.manifest.threshold, a.manifest.threshold)
    rows = [summarize("B1", y, p, a.manifest.threshold, groups),
            summarize("B3", y[full], routed[full], b.manifest.threshold, groups[full]),
            summarize("fallback", y[~full], p[~full], a.manifest.threshold, groups[~full]),
            summarize("routed", y, routed, thresholds, groups)]
    run = dict(run_id="016", seed=42, dataset_revision=a.manifest.dataset_revision,
               split="pilot-validation", split_hash=b.manifest.split_sha256,
               threshold_b1=a.manifest.threshold, threshold_b3=b.manifest.threshold)
    return [run | row for row in rows]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("models", "pilot", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    rows = replay(args.models, args.pilot)
    with args.output.open("x", newline="", encoding="utf8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
