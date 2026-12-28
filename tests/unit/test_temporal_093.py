import builtins
import json
import symtable
from collections import Counter

import numpy as np
import pytest

from phisingml.training import temporal_093 as t
from phisingml.training.leakage_guard import LeakageError
from phisingml.training.stage_093 import build


def fixture():
    # In each role, eight groups with two pages and eight singleton groups.
    g = np.concatenate(
        [
            np.repeat(np.arange(16 * i, 16 * i + 8), 2).tolist() + list(range(16 * i + 8, 16 * i + 16))
            for i in range(6)
        ]
    )
    y = np.tile([0, 1] * 12, 6)
    early = tuple(np.arange(24 * i, 24 * i + 24) for i in range(3))
    return early, np.arange(72, 120), np.arange(120, 144), g, y


def test_match_holds_out_unseen_labels_and_preserves_cell_counts():
    early, pool, held, g, y = fixture()
    before = t.match93(early, pool, held, g, y, 47, 1)
    modified = y.copy()
    modified[held] = -1
    after = t.match93(early, pool, held, g, modified, 47, 1)
    assert set(before) == set(t.ARMS) and len(before) == 10
    for arm, blocks in before.items():
        assert not t.cross81(g, blocks)
        for expected, actual in zip(blocks, after[arm], strict=True):
            np.testing.assert_array_equal(expected, actual)
        assert np.array_equal(blocks[-1], held)
        if arm in t.ARMS[:8]:
            for old, new, key in zip(early, blocks[:3], arm, strict=True):
                assert np.array_equal(y[old], y[new])
                assert Counter(Counter(g[old]).values()) == Counter(Counter(g[new]).values())
                assert np.count_nonzero(old != new) == (6 if key == "M" else 0)
    assert len(before["SMALL"][0]) == 18 and len(before["PLUS"][0]) == 30
    assert len(set(g[before["PLUS"][0]])) == 20


def test_cannot_share_a_group_or_recycle_donors():
    early, pool, held, g, y = fixture()
    with pytest.raises(AssertionError):
        t.match93(early, np.r_[pool, held[0]], held, g, y, 47, 1)
    blocks = t.match93(early, pool[:4], held, g, y, 47, 1)["MMM"]
    assert sum(np.isin(b, pool).sum() for b in blocks) == 4


def test_proof_fails_on_foreign_role(monkeypatch):
    early, _pool, held, g, y = fixture()
    monkeypatch.setattr(t, "INFO", {"revision": "v1"}, raising=False)
    ids = list(map(str, range(len(y))))
    proof = t.proof93(ids, g, (*early, held), 47, 1)
    assert proof["roles"]["held"]["n"] == len(held)
    ids[held[-1]] = ids[0]
    with pytest.raises(LeakageError):
        t.proof93(ids, g, (*early, held), 47, 1)


def test_offline_stage(tmp_path):
    out = tmp_path / "job"
    build(out, "a" * 40)
    meta = json.loads((out / "kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    assert len(meta["dataset_sources"]) == 5 and not meta["kernel_sources"]
    assert not any(
        any(word in s for word in ("comp", "confirm", "test", "snapshot")) for s in meta["dataset_sources"]
    )
    code = (out / "train.py").read_text(encoding="utf-8")
    assert 'filters=[("split","=","train")]' in code
    assert (
        code.index("pin = pin_cut(rec)")
        < code.index("verify_cut(record")
        < code.index("logits83(tree,x[held])")
    )
    assert code.index("proofs[arm] = proof93") < code.index("tp,cp = fit93")
    table = symtable.symtable(code, "train.py", "exec")

    def refs(scope):
        used = {s.get_name() for s in scope.get_symbols() if s.is_referenced() and s.is_global()}
        return used.union(*(refs(c) for c in scope.get_children()))

    defined = {
        s.get_name() for s in table.get_symbols() if s.is_assigned() or s.is_imported() or s.is_namespace()
    }
    assert not refs(table) - defined - set(dir(builtins))


def test_preserves_lexical_group_codes_for_091_split():
    numeric = np.array([1, 2, 10, 11])
    names = numeric.astype(str)
    order = t.group_order93(names, numeric)
    assert np.unique(order, return_inverse=True)[1].tolist() == [0, 3, 1, 2]
    with pytest.raises(AssertionError):
        t.group_order93(numeric, numeric)
    with pytest.raises(AssertionError):
        t.group_order93(names[::-1], numeric)


def test_real_093_artifacts_reproduce_091_and_locked_tables():
    from phisingml.training import report_093 as report

    report.check()


def test_offline_audit_rejects_unplanned_calibration_change(monkeypatch):
    from phisingml.training import report_093 as report

    original = report.records

    def changed(name, *args):
        rows = original(name, *args)
        if name == "roles":
            next(r for r in rows if r["arm"] == "MOO" and r["role"] == "cal")["order_sha"] = "wrong"
        return rows

    monkeypatch.setattr(report, "records", changed)
    with pytest.raises(LeakageError, match="wrong role changed"):
        report.validate_run()


def test_offline_audit_rejects_foreign_091_seed_proof(monkeypatch):
    from phisingml.training import report_093 as report

    original = report.read

    def changed(path):
        data = original(path)
        if path.name == "kaggle-log.json":
            proof = next(v for v in data if v["data"].startswith("ROLE PROOF 47 "))
            proof["data"] = "ROLE PROOF 47 9931 foreign foreign"
        return data

    monkeypatch.setattr(report, "read", changed)
    with pytest.raises(LeakageError, match="091 role proof"):
        report.validate_run()


def test_offline_gate_uses_strict_two_percent_boundary():
    from phisingml.training import report_093 as report

    row = {
        "tp": 8,
        "fn": 2,
        "fp": 1,
        "tn": 49,
        "n": 60,
        "positive": 10,
        "negative": 50,
        "recall": 0.8,
        "fpr": 0.02,
        "precision": 8 / 9,
        "pass80": "False",
        "pass90": "False",
    }
    report.validate_counts(row)
    with pytest.raises(LeakageError, match="incorrect gate"):
        report.validate_counts({**row, "pass80": "True"})
