import numpy as np
import pytest

pytest.importorskip("xgboost")
import pandas as pd

from phisingml.datasets.independent_validation import remove_overlap
from phisingml.training.b1_candidates import strict_threshold


def test_fpr_exactly_two_percent_is_excluded_and_ties_are_kept():
    y = np.array([1, 1] + [0] * 50)
    p = np.array([.9, .7, .7] + [.1] * 49)
    assert strict_threshold(y, p) == .9


def test_route_budget_accounts_for_fallback_errors():
    y = np.array([1, 1] + [0] * 90)
    p = np.array([.9, .7, .8] + [.1] * 89)
    assert strict_threshold(y, p, extra_fp=1, all_negative=100) == .9


def test_independent_validation_removes_transitive_overlap():
    prior = pd.DataFrame([dict(domain="old", snapshot_id="p", url_hash="u0", content_hash="h0",
                               cluster="c1")])
    data = pd.DataFrame([
        dict(domain="bridge", snapshot_id="a", url_hash="u1", content_hash="h1", cluster="c1"),
        dict(domain="bridge", snapshot_id="b", url_hash="u2", content_hash="h2", cluster="c2"),
        dict(domain="new", snapshot_id="c", url_hash="u3", content_hash="h3", cluster="c3"),
    ])
    data = data.assign(error="", label=1, coverage=28)
    survivors, counts = remove_overlap(data, prior)
    assert survivors.snapshot_id.tolist() == ["c"]
    assert counts["group_overlap"] == 2
