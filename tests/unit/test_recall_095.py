import builtins
import json
import symtable
from collections import defaultdict

import numpy as np
import pytest

from phisingml.training import recall_095 as job
from phisingml.training.stage_095 import build, role_hashes


def scores(p, q):
    a, b = np.asarray(p, dtype=float), np.asarray(q, dtype=float)
    return {"B1": a, "B3": b, "W50": (a + b) / 2}


def test_locked_margin_signs_and_equality_at_cut():
    old = scores([0.4, 0.8, 0.6, 0.8], [0.4, 0.2, 0.8, 0.6])
    new = scores([0.4, 0.8, 0.6, 0.8], [0.6, 0.4, 0.4, 0.4])
    t0 = {"B1": 0.5, "B3": 0.5, "W50": 0.65}
    t1 = {"B1": 0.5, "B3": 0.5, "W50": 0.6}
    decision, counts, values = job.paired95(old, new, t0, t1)
    assert decision[0].tolist() == [False, True, True, True]
    assert decision[4].tolist() == [False, True, False, True]
    assert counts["W50_joint"].tolist() == [False, True, False, False]
    assert counts["W50_score_only"].tolist() == [False, False, True, False]
    assert np.allclose(values["W50_m1"] - values["W50_m0"], values["B3_ds"] / 2 + 0.05)
    flags = job.mechanisms95(np.array([False]), np.array([True]), np.array([-0.01]), -0.03)
    assert flags["cut_only"][0]


def test_forbid_moved_b1_or_non_equal_weights():
    a = scores([0.9], [0.1])
    t = {"B1": 0.5, "B3": 0.5, "W50": 0.5}
    for other in [scores([0.7], [0.1]), {**a, "W50": np.array([0.7])}]:
        with pytest.raises(AssertionError):
            job.paired95(a, other, t, t)
    with pytest.raises(AssertionError):
        job.paired95(a, a, t, {**t, "B1": 0.4})


def test_b1_capture_does_not_imply_w50_capture_and_no_raw_scores():
    y = np.array([1, 1, 1, 0])
    p = [0.55, 0.2, 0.85, 0.3]
    old, new = scores(p, [0.2, 0.2, 0.4, 0.7]), scores(p, [0.6, 0.9, 0.8, 0.9])
    t = {"B1": 0.5, "B3": 0.5, "W50": 0.6}
    output = []
    sums = defaultdict(lambda: defaultdict(int))
    job.tally95(
        output, sums, 47, 1, 1, "held", y, np.arange(4), np.array([True, False, False, False]), old, new, t, t
    )
    held = [x for x in output if x["subset"] == "all"]
    assert sum(x["n"] for x in held) == 4
    assert sum(x["n"] for x in output if x["subset"] == "without_largest") == 3
    assert sum(x["n"] for x in held if x["label"] and x["b1"] and not x["w_before"]) == 1
    assert sums["held", 1, "b3_gain"]["n"] == 3
    assert sums["held", 1, "gain_w_missed"]["n"] == 2
    assert all(set(v) == {"part", "label", "event", "n"} for v in job.finish95(sums))
    assert not any(k in held[0] for k in ("id", "url", "score", "p1"))


def test_rebuild_094_stage_before_subsetting(tmp_path):
    path = tmp_path / "job"
    build(path, "f" * 40)
    meta = json.loads((path / "kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    assert len(meta["dataset_sources"]) == 7 and len(role_hashes()) == 400
    src = (path / "train.py").read_text(encoding="utf-8")
    assert src.index("verify_cut(saved[pin]") < src.index('tally95(out["transitions"]')
    assert 'ARM94 = ["OOO","FREE1","FREE2","FREE3"]' in src
    top = symtable.symtable(src, "train.py", "exec")
    allowed = set(dir(builtins)) | {
        s.get_name() for s in top.get_symbols() if s.is_assigned() or s.is_imported()
    }

    def visit(scope):
        missing = {s.get_name() for s in scope.get_symbols() if s.is_global() and s.is_referenced()} - allowed
        assert not missing, (scope.get_name(), missing)
        for sub in scope.get_children():
            visit(sub)

    visit(top)


def test_reject_inconsistent_margin_direction():
    from phisingml.training.leakage_guard import LeakageError
    from phisingml.training.report_095 import validate_cell

    p = [0.55, 0.2, 0.85, 0.3]
    t = {"B1": 0.5, "B3": 0.5, "W50": 0.6}
    output = []
    job.tally95(
        output,
        defaultdict(lambda: defaultdict(int)),
        47,
        1,
        1,
        "tune",
        np.array([1, 1, 1, 0]),
        np.arange(4),
        np.zeros(4, bool),
        scores(p, [0.2, 0.2, 0.4, 0.7]),
        scores(p, [0.6, 0.9, 0.8, 0.9]),
        t,
        t,
    )
    cell = next(x for x in output if x["b3_before"] == 0 and x["b3_after"] == 1)
    validate_cell(cell)
    with pytest.raises(LeakageError, match="direction coverage"):
        validate_cell({**cell, "B3_score_only": 0})


def test_reject_shifted_prior_threshold():
    from phisingml.training.leakage_guard import LeakageError
    from phisingml.training.report_095 import PREV, records, same_decision

    row = records("folds", PREV)[0]
    with pytest.raises(LeakageError, match="094 split or cut"):
        same_decision({**row, "threshold": str(float(row["threshold"]) + 1e-5)}, row)


def test_095_real_replay_with_paired_accounting():
    from phisingml.training.report_095 import check

    check()
