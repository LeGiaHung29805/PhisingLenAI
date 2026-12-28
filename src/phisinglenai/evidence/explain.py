"""Signed model terms on the pre-calibration scale. No snapshot text leaves this module."""
from dataclasses import dataclass
from math import comb, fsum
from time import monotonic

import numpy as np
from scipy.special import expit, logit

from phisinglenai.evidence.audit import LEXICAL
from phisinglenai.features.schema import A, NAMES
from phisinglenai.features.web import url_features
from phisinglenai.inference.b1 import counts

REFERENCE = "https://example.org/"
# Weight of a leaf in the single-reference interventional Shapley game.
# U must use the sample and V must use the reference to reach this leaf.
_WEIGHTS = np.array([[1 / (u * comb(u + v, u)) if u else 0.0
                      for v in range(len(A) + 1)] for u in range(len(A) + 1)])


def tree_shap(model, x, reference, deadline):
    """Exact fixed-reference TreeSHAP for numeric Extra Trees, averaged over the forest.

    Follow both possible children only at disagreements. Repeated splits on a
    feature reuse its existing choice. A leaf worth v contributes +v/(|U| C)
    for each member of U, -v/(|V| C) for V, C = choose(|U|+|V|, |U|).
    This avoids imputing branch frequencies absent from the PLA1 format.
    """
    at = model.roots
    present = np.zeros(len(at), dtype=np.uint32)
    absent = np.zeros_like(present)
    leaves = []
    visited = 0
    while at.size:
        if monotonic() >= deadline:
            raise TimeoutError()
        visited += len(at)
        if visited > len(model.nodes):
            raise ValueError("Unexpected shared or cyclic tree nodes")
        nodes = model.nodes[at]
        end = nodes["feature"] == -1
        if end.any():
            leaves.append((present[end], absent[end], nodes["value"][end]))
        if end.all():
            break
        split = nodes[~end]
        u, v = present[~end], absent[~end]
        feature = split["feature"]
        bit = np.left_shift(np.uint32(1), feature.astype(np.uint32))
        sample = np.where(x[feature] <= split["value"], split["left"], split["right"])
        base = np.where(reference[feature] <= split["value"], split["left"], split["right"])
        different = sample != base
        take_sample = ~different | ((v & bit) == 0)
        take_base = different & ((u & bit) == 0)
        at = np.concatenate((sample[take_sample], base[take_base]))
        present = np.concatenate(((u | np.where(different, bit, np.uint32(0)))[take_sample],
                                  u[take_base]))
        absent = np.concatenate((v[take_sample], (v | bit)[take_base]))

    u, v, values = (np.concatenate(chunk) for chunk in zip(*leaves, strict=True))
    a, b = np.bitwise_count(u), np.bitwise_count(v)
    positive, negative = values * _WEIGHTS[a, b], values * _WEIGHTS[b, a]
    contributions = np.array([positive[(u & (1 << i)) != 0].sum()
                              - negative[(v & (1 << i)) != 0].sum() for i in range(len(A))])
    return contributions / len(model.roots)


@dataclass(frozen=True)
class Decomposition:
    names: tuple[str, ...]
    terms: np.ndarray
    base: float
    raw: float
    score: float
    # Each component retains its own output space, before logistic fusion.
    components: tuple = ()

    def ranked(self):
        if not (len(self.names) == len(self.terms) and np.isfinite(self.terms).all()):
            raise ValueError("Invalid terms")
        order = np.argsort(-np.abs(self.terms), kind="stable")
        return [int(i) for i in order[:5] if self.terms[i] != 0]

    def audit(self, top):
        def summary(base, terms, output):
            rest = fsum(float(t) for i, t in enumerate(terms) if i not in top)
            return dict(base_value=float(base), remainder=rest, raw_output=float(output))

        audit = summary(self.base, self.terms, self.raw)
        parts = {}
        for name, base, terms, output, weight in self.components:
            parts[name] = dict(**summary(base, terms, output), weight=float(weight),
                               top=[float(terms[i]) for i in top])
        return audit, parts


def _linear(model, row, x):
    vector, scaled = model.vector(row, x)
    # The whole hashed block is one group. A column does not identify a substring.
    return np.append(scaled * model.linear[-len(A):], vector.data @ model.linear[vector.indices])


def explain_b1(model, cal, x, row, deadline):
    ref = np.asarray(url_features(REFERENCE), dtype=np.float32)
    ref_row = counts(REFERENCE)
    svm0, forest0 = model.margins(ref_row, ref)
    svm, forest = model.margins(row, x)
    linear = _linear(model, row, x) - _linear(model, ref_row, ref)
    trees = np.append(tree_shap(model, x, ref, deadline), 0.)
    terms = cal.linear * linear + cal.forest * trees
    raw = cal.linear * svm + cal.forest * forest + cal.intercept
    base = cal.linear * svm0 + cal.forest * forest0 + cal.intercept
    return Decomposition(A + (LEXICAL,), terms, base, raw, float(expit(raw)), (
        ("linear_svc", svm0, linear, svm, cal.linear),
        ("extra_trees", forest0, trees, forest, cal.forest),
    ))


def explain_b3(model, cal, x):
    from catboost import Pool
    pool = Pool(x[None, :], thread_count=1)
    raw = float(model.model.predict(pool, prediction_type="RawFormulaVal", thread_count=1)[0])
    shap = model.model.get_feature_importance(pool, type="ShapValues", thread_count=1)
    if shap.shape != (1, len(NAMES) + 1):
        raise ValueError("Unexpected F07 SHAP shape")
    p = np.clip(expit(raw), 1e-7, 1 - 1e-7)
    score = float(expit(cal.slope * logit(p) + cal.intercept))
    return Decomposition(NAMES, shap[0, :-1], float(shap[0, -1]), raw, score)


def decompose(loaded, item, deadline):
    x = np.asarray(list(item.features.values()), dtype=np.float32)
    if tuple(item.features) != tuple(loaded.manifest.features) or not np.isfinite(x).all():
        raise ValueError("Feature mismatch")
    cal = loaded.manifest.calibration
    if loaded.manifest.mode == "B3":
        return explain_b3(loaded.model, cal, x)
    return explain_b1(loaded.model, cal, x, counts(item.url), deadline)
