import csv
import json

import pytest

from phisingml.training.history_082 import OUT, check_folds, read
from phisingml.training.leakage_guard import (
    LeakageError, ROLES, bind_cut, check_split, pin_cut, verify_cut,
)

PARAMS = dict(route="ROOT-W50", model_sha="a"*64, calibration_sha="b"*64,
              threshold=0.51, budget_per_mille=15)


def split(rows):
    return check_split(rows, revision="rev", grouping="bridge", seed=47, fold=1,
                       expected_ids=list(ROLES))


def roles():
    return {r: [(r, "group-" + r)] for r in ROLES}


@pytest.mark.parametrize("error", ["duplicate", "cross", "missing", "empty", "extra", "null"])
def test_reject_bad_split(error):
    rows = roles()
    if error == "duplicate":
        rows["held"] = [("cal", "other")]
    if error == "cross":
        rows["held"] = [("held", "group-tune")]
    if error == "missing":
        del rows["learn"]
    if error == "empty":
        rows["cal"] = []
    if error == "extra":
        rows["tune"].append(("foreign", "group-tune"))
    if error == "null":
        rows["held"] = [("held", "")]
    with pytest.raises(LeakageError):
        split(rows)


def test_reject_foreign_cut_all_real_folds():
    proofs = read(OUT / "proofs.json")
    for p in proofs:
        if p["grouping"] != "original":
            continue
        # Synthetic cut on real 047 membership. Historical models do not have pins.
        cut = bind_cut(p, **PARAMS)
        for new in proofs:
            if new["grouping"] == "original" or (new["seed"], new["fold"]) != (p["seed"], p["fold"]):
                continue
            assert p["roles"]["tune"] != new["roles"]["tune"]
            with pytest.raises(LeakageError):
                verify_cut(cut, new, pinned_sha=pin_cut(cut), **PARAMS)


@pytest.mark.parametrize("field,value", [
    ("model_sha", "c"*64), ("calibration_sha", "c"*64), ("route", "B1"),
    ("threshold", 0.511), ("budget_per_mille", 20), ("threshold", float("nan")),
    ("seed", 147), ("fold", 2), ("revision", "new"), ("grouping", "dom"),
])
def test_reject_changed_parameters(field, value):
    p = split(roles())
    cut = bind_cut(p, **PARAMS)
    actual = PARAMS.copy()
    if field in p:
        p[field] = value
    else:
        actual[field] = value
    with pytest.raises(LeakageError):
        verify_cut(cut, p, pinned_sha=pin_cut(cut), **actual)


def test_tamper_and_missing_provenance(tmp_path):
    p = split(roles())
    cut = bind_cut(p, **PARAMS)
    pin = pin_cut(cut)
    row = dict(PARAMS, seed=47, fold=1, cut_sha256=pin, split_sha256=cut['split_sha256'])
    with (tmp_path / "folds.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=row)
        writer.writeheader()
        writer.writerow(row)
    with pytest.raises(LeakageError):
        check_folds(tmp_path)
    path = tmp_path / "cuts.json"
    path.write_text(json.dumps({pin: dict(split=p, cut=cut)}))
    check_folds(tmp_path)
    cut["source"] = "held"
    path.write_text(json.dumps({pin: dict(split=p, cut=cut)}))
    with pytest.raises(LeakageError):
        check_folds(tmp_path)
