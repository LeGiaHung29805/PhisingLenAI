import numpy as np
import pytest

from phisingml.training.leakage_guard import LeakageError
from phisingml.training.nested_083 import routes83, decisions83, tune83
from phisingml.training.paired_084 import (
    paired84, shift84, concentration84, draws84, transitions84, intervals84, sensitivity84,
)


def test_changes_and_missing_fallback():
    y = np.array([0, 0, 1, 1])
    full = np.array([False, True, True, True])
    p = np.array([.45, .45, .52, .4])
    s = routes83(p, np.where(full, p, np.nan), full)
    before = dict(B1=.4, B3=.5, W50=.5)
    after = dict(B1=.5, B3=.4, W50=.4)
    rows = dict(transitions84(y, full, s, s, before, after))
    assert rows["W50"]["score_first"] == rows["W50"]["score_second"] == 0
    assert rows["W50"]["fp_added"] == rows["W50"]["fp_fixed"] == 1
    assert rows["W50"]["tp_saved"] == 1 and rows["W50"]["cut_first"] == 3
    assert rows["B3"]["n"] == 3
    with pytest.raises(LeakageError):
        paired84(y, p, p)


def test_score_only():
    y = np.array([1, 0])
    full = np.ones(2, bool)
    a = np.array([.3, .6])
    b = 1-a
    c = dict(B1=.5, B3=.5, W50=.5)
    for _, row in transitions84(y, full, routes83(a, a, full), routes83(b, b, full), c, c):
        assert row["score_first"] == row["score_second"] == 2
        assert row["cut_first"] == row["cut_second"] == 0


def test_exact_rate_decomposition_with_empty_cells():
    a = np.zeros(4, int), np.array([1, 0, 0, 0], bool), np.array([0, 0, 1, 1])
    b = np.zeros(4, int), np.array([1, 1, 0, 1], bool), np.array([0, 1, 1, 2])
    rows = shift84(a, b)
    assert sum(r["mix_pp"] for r in rows) == 12.5
    assert sum(r["within_pp"] for r in rows) == 37.5
    assert rows[2]["supported"] == 0 and rows[2]["tune_rate"] is None


def test_strict_two_percent_and_group_removal():
    y = np.zeros(100, int)
    g = np.arange(100)
    d = g < 2
    r = concentration84(y, g, d)
    assert r["cap2"] == r["excess"] == 1 and r["still_over"] == 0
    assert r["without_top"] == 1/99
    g[1] = 0
    assert concentration84(y, g, d)["top_fp"] == 2


def test_bootstrap_preserves_repeated_rows_and_seeds():
    g = np.repeat(np.arange(10), 2)
    y = np.arange(20) % 2
    for ix in draws84(g, np.random.default_rng(42), 15):
        n = np.bincount(ix, minlength=len(y))
        np.testing.assert_array_equal(n[::2], n[1::2])
    mask = np.ones(len(g), bool)
    masks = dict(all=mask, html=mask, https_root=mask, https_path=mask)
    a, b = np.zeros((5, len(g)), bool), np.zeros((5, len(g)), bool)
    b[0] = y
    rows = intervals84(y, g, masks, {"W50": (a, b)}, reps=60)
    for r in rows:
        assert r["delta_pp_lo"] == r["delta_pp_hi"] == (20 if r["metric"] == "recall" else 0)


def test_resampling_locked_decisions():
    rng = np.random.default_rng(42)
    y = np.tile([0, 1], 100)
    g = np.arange(len(y))//2
    f = np.ones(len(y), bool)
    s = routes83(rng.random(len(y)), rng.random(len(y)), f)
    cuts, _, _ = tune83(y, f, s)
    d = decisions83(s, f, cuts)["W50"]
    a = sensitivity84(47, 1, (y, g, f, s), (y, g, f, s, d), 50)
    b = sensitivity84(47, 1, (y, g, f, s), (y, g, f, s, d), 50)
    assert a == b and [r["reps"] for r in a] == [50, 50]


def test_tune_boundary_cannot_change_fp_or_move_cut():
    from phisingml.training.paired_084 import check_tune84

    y = np.array([0, 0, 1, 1])
    f = np.ones(4, bool)
    cut = .75
    p = np.array([.3, .1, np.nextafter(cut, 0), .9])
    scores = routes83(p, p, f)
    cuts = dict.fromkeys(scores, cut)
    refs = dict.fromkeys(scores, (cut, 2, 0, 4))
    rows = check_tune84(y, f, scores, cuts, refs)
    assert rows[0]["replay_tp"] == 1 and rows[0]["just_below"] == 1
    assert cuts["B1"] == cut and p[2] < cut
    with pytest.raises(LeakageError):
        check_tune84(y, f, scores, cuts, dict(refs, B1=(cut, 2, 1, 4)))
    p[2] = .749999
    with pytest.raises(LeakageError):
        check_tune84(y, f, routes83(p, p, f), cuts, refs)


def test_paired_evidence():
    from phisingml.training.report_084 import DIR84, records, summary, validate_files

    assert validate_files(DIR84) == 16
    rows = list(summary(DIR84))
    assert records(DIR84 / "summary.csv") == [{k: str(v) for k, v in row.items()} for row in rows]
