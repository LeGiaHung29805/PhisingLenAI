import pytest

pytest.importorskip("xgboost")
import numpy as np
from eval.ml.evaluate import threshold, metrics, group_ci


def test_threshold_avoids_false_positives_at_tie():
    y = np.array([0,0,1,1])
    p = np.array([0.1,0.6,0.6,0.9])
    t = threshold(y,p,0.01)
    assert t == 0.9
    assert metrics(y,p,t)["recall"]==0.5
    assert metrics(y,p,t)["fp"]==0
    assert threshold(y,np.full(4,.5),.01) is None
    with pytest.raises(ValueError):
        threshold(np.ones(4),p,.01)


def test_paired_bootstrap_identical():
    y=np.array([0,1]*8)
    result=group_ci(y,{"ref":y,"other":y},np.repeat(np.arange(8),2),100,42)
    assert result["other"]["delta_vs_first_macro_f1"] == [0,0]
    assert result["ref"]["recall"]==[1,1]


def test_single_class_bootstrap_reports_undefined_metrics():
    y = np.ones(8, dtype=int)
    result = group_ci(y, {"ref": y}, np.arange(8), 10, 42)
    assert result["ref"]["recall"] == [1, 1]
    assert result["ref"]["fpr"] == [None, None]
    assert result["ref"]["macro_f1"] == [None, None]
