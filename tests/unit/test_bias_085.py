import numpy as np
import pytest

from phisingml.training.bias_085 import (
    boot85, collision85, coverage85, donor85, errors85, masks85, matched85,
)


def test_donors_exclude_entire_own_group_and_keep_unsupported():
    cells = np.array([1, 1, 1, 1, 2, 2, 3])
    g = np.array([7, 7, 9, 8, 11, 11, 9])
    for seed in range(30):
        d, ok = donor85(cells, g, np.random.default_rng(seed))
        assert ok.tolist() == [True]*4 + [False]*3
        assert (g[d[ok]] != g[ok]).all()
        np.testing.assert_array_equal(cells[d], cells)
        np.testing.assert_array_equal(d[~ok], [4, 5, 6])


def test_shape_strata_keep_query_scheme_and_subdomain():
    codes = np.arange(16)
    groups = np.arange(16)
    d, ok = donor85(codes & ~4, groups, np.random.default_rng(85))
    assert ok.all()
    np.testing.assert_array_equal(d, codes ^ 4)


def test_match_uses_only_pairs_in_the_same_cell():
    y = np.array([0, 1, 1, 0, 1, 1])
    p = np.array([.3, .5, .6, .8, .4, .2])
    s = matched85(y, p, np.array([0, 0, 0, 1, 1, 2]))
    assert s["auc_matched"] == pytest.approx(2/3)
    assert s["pairs"] == 3 and s["possible"] == 8 and s["covered_rows"] == 5
    assert matched85(y, p, y)["auc_matched"] is None


def test_collision_and_missing_class():
    y = np.array([0, 1, 1, 1])
    assert collision85(y, ["a", "a", "a", "b"]) == dict(
        n=4, unique=2, mixed=1, mixed_rows=3, min_errors=1)
    assert coverage85(y[1:], y[1:])["neg_groups"] == 0
    assert coverage85(y[:0], y[:0])["positive_rate"] is None


def test_group_resampling_and_persistent_errors():
    y = np.arange(20) % 2
    g = np.arange(20)//2
    flip = np.tile(1-y, (5, 1)).astype(bool)
    flip[:, 0] = False
    flip[0, 1] = True
    stats = boot85(y, g, flip, 100)
    assert stats["recall_draws"] == 100 and stats["fpr_hi"] == 1
    out = {"persistent": []}
    votes = dict.fromkeys(["B1", "B3", "W50"], flip)
    errors85(y, g, {"html": y >= 0}, votes, {"W50": flip.astype(float)}, .5, out)
    fp, fn = out["persistent"]
    assert fp["always"] == fp["ever"] == 9
    assert fn["always"] == 9 and fn["ever"] == 10 and fn["far_joint"] == 9


def test_masks_do_not_count_missing_html_in_bias_cohorts():
    code = np.arange(16)
    full = code != 12
    m = masks85(code//4, code, full, np.zeros((16, 3), bool))
    assert m["https_path"].sum() == 3
    assert m["https_root"].sum() == 4
    assert not m["cell_12"].any() and m["all"].sum() == 16


def test_common_support_does_not_fill_absent_cells_with_zero():
    import pandas as pd
    from phisingml.training.report_085 import decompose
    left = pd.DataFrame({"tp": [20, 0, 10], "positive": [20, 20, 12]})
    right = pd.DataFrame({"tp": [20, 10, 21], "positive": [40, 20, 21]})
    result = decompose(left, right, "tp", "positive")
    assert result["shared"] == 2
    assert result["left_coverage"] == pytest.approx(40/52)
    assert result["right_coverage"] == pytest.approx(60/81)
    assert result["delta_pp"] == 0
    assert result["mix_pp"] == pytest.approx(100/6)
    assert result["within_pp"] == pytest.approx(-100/6)


def test_no_common_support_is_not_zero_delta():
    import pandas as pd
    from phisingml.training.report_085 import decompose
    left = pd.DataFrame({"fp": [2, 1], "negative": [25, 5]})
    right = pd.DataFrame({"fp": [1, 1], "negative": [5, 25]})
    result = decompose(left, right, "fp", "negative")
    assert result["shared"] == 0 and "delta_pp" not in result


def test_kaggle_085_tables(monkeypatch):
    from phisingml.training import report_085

    monkeypatch.setattr(report_085.sys, "argv", ["report_085", "--check"])
    report_085.main()
