"""Verify M6 on the hash-pinned development pilot. These rows have no raw snapshots."""
import argparse
import json
from math import fsum
from pathlib import Path
from time import monotonic, perf_counter

import numpy as np

from eval.ml.replay_016 import CALIBRATION, EXPECTED, artifact, digest, encode, inputs
from phisinglenai.evidence.audit import TOLERANCE, VERSION
from phisinglenai.evidence.explain import explain_b1, explain_b3


def check(mode, bundle, frame, lexical):
    cal = bundle.manifest.calibration
    residuals, differences, timings, decisions = [], [], [], []
    components = {}
    n_terms = 0
    for i, row in enumerate(frame.itertuples()):
        if mode == "B3" and row.coverage != 62:
            continue
        x = np.asarray(row.features, np.float32)
        if len(x) != row.coverage or not np.isfinite(x).all():
            raise ValueError("Incompatible vector")
        start = perf_counter()
        if mode == "B1":
            original = bundle.model.score_counts(lexical[i], x[:28], cal)
            values = explain_b1(bundle.model, cal, x[:28], lexical[i], monotonic() + 10)
        else:
            original = bundle.model.score(None, x, cal)
            values = explain_b3(bundle.model, cal, x)
        top = values.ranked()
        summary, parts = values.audit(top)
        timings.append((perf_counter() - start) * 1000)
        n_terms += len(top)
        total = fsum([values.base, *values.terms[top], summary["remainder"]])
        residuals.append(abs(total - values.raw))
        for key, part in parts.items():
            total = fsum([part["base_value"], *part["top"], part["remainder"]])
            components.setdefault(key, []).append(abs(total - part["raw_output"]))
        differences.append(abs(original - values.score))
        threshold = bundle.manifest.threshold
        if (original >= threshold) != (values.score >= threshold):
            raise ValueError("Decision changed")
        decisions.append((int(row.label), original >= threshold))
    matrix = tuple(decisions.count(pair) for pair in [(1, True), (0, True), (0, False), (1, False)])
    if (matrix != EXPECTED[mode] or not np.isfinite(differences).all() or max(differences) > 1e-8
            or any(not np.isfinite(v).all() or max(v) >= TOLERANCE for v in [residuals, *components.values()])):
        raise ValueError("Pilot parity or additivity failed")
    return dict(n=len(decisions), tp_fp_tn_fn=matrix, terms=n_terms, threshold=threshold,
                score_error_max=max(differences), additivity_error_max=max(residuals),
                component_error_max={k: max(v) for k, v in components.items()},
                scoring_and_xai_p95_ms=round(float(np.percentile(timings, 95)), 3))


def replay(models, pilot):
    frame, lexical = inputs(pilot)
    a, b = artifact(models, "B1"), artifact(models, "B3")
    metadata = dict(B1=a.manifest.calibration.model_dump(), B3=b.manifest.calibration.model_dump(),
                    thresholds=dict(b1=a.manifest.threshold, b3=b.manifest.threshold))
    if digest(encode(metadata)) != CALIBRATION:
        raise ValueError("Wrong calibration")
    return dict(run_id="016", version=VERSION, dataset_revision=a.manifest.dataset_revision,
                split_hash=b.manifest.split_sha256, split="pilot-validation", locator_coverage=None,
                B1=check("B1", a, frame, lexical), B3=check("B3", b, frame, lexical))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for key in ("models", "pilot", "output"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    report = replay(args.models, args.pilot)
    with args.output.open("x", encoding="utf8", newline="\n") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")
