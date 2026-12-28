import ast
import json
import symtable
from collections import Counter

import numpy as np
import pytest

from phisingml.training import url_structure_094 as job
from phisingml.training.leakage_guard import LeakageError
from phisingml.training.stage_094 import build


def fixture():
    # Multiple rows per group, two classes per group, four distinct URL profiles.
    g = np.repeat(np.arange(120), 2)
    y = np.arange(len(g)) % 2
    core = (g + y) % 4
    early = tuple(np.arange(a, b) for a, b in [(0, 96), (96, 112), (112, 128)])
    return early, np.arange(128, 224), np.arange(224, 240), g, y, core


def test_same_slots_matching_and_blinded_held():
    early, donors, held, g, y, core = fixture()
    before = job.match94(early, donors, held, g, y, core, 47, 1, 1)
    y2 = y.copy()
    y2[held] = -1
    core2 = core.copy()
    core2[held] = -1
    after = job.match94(early, donors, held, g, y2, core2, 47, 1, 1)
    assert len({meta["slots_sha"] for _, _, meta in before.values()}) == 1
    assert len(before) == 4
    for key, (parts, expected, meta) in before.items():
        idx = parts[0]
        mask = job.MASKS94[key[:-1]]
        assert meta["swapped"] == 24 and meta["matched_groups"] == 12 and meta["missing"] == 0
        assert np.array_equal(np.sort(np.concatenate(parts)), np.sort(expected))
        assert Counter(Counter(g[idx]).values()) == Counter({2: 48})
        assert np.array_equal(y[idx], y[early[0]])
        assert np.array_equal(core[idx] & mask, core[early[0]] & mask)
        assert np.array_equal(idx, after[key][0][0])
        assert meta == after[key][2]
        assert np.array_equal(parts[-1], held)
    assert not np.array_equal(core[before["FREE1"][0][0]], core[early[0]])


def test_shortage_and_no_group_reuse():
    early, donors, held, g, y, core = fixture()
    plans = job.match94(early, donors[:6], held, g, y, core, 47, 1, 2)
    for parts, _, meta in plans.values():
        assert meta["missing"] == 9
        assert len(set(parts[0]) & set(donors)) == 6
    with pytest.raises(ValueError, match="no matched groups"):
        job.match94(early, donors[:0], held, g, y, core, 47, 1, 3)
    with pytest.raises(AssertionError):
        job.match94(early, np.r_[donors, held[0]], held, g, y, core, 47, 1, 3)


def test_proof_rejects_changed_population():
    early, donors, held, g, y, core = fixture()
    blocks, pop, _ = job.match94(early, donors, held, g, y, core, 47, 1, 3)["BOTH3"]
    ids = list(map(str, range(len(g))))
    assert job.proof94(blocks, pop, ids, g, "revision", 47, 1)["roles"]["learn"]["n"] == 96
    with pytest.raises(LeakageError):
        job.proof94(blocks, pop[:-1], ids, g, "revision", 47, 1)


def test_staged_runtime_is_complete_and_private(tmp_path):
    import builtins

    path = tmp_path / "job"
    build(path, "d" * 40)
    meta = json.loads((path / "kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    assert not meta["kernel_sources"] and len(meta["dataset_sources"]) == 7
    src = (path / "train.py").read_text(encoding="utf8")
    assert "def run83(" not in src and "def run94(" in src and "def match94(" in src
    assert not any(isinstance(n, ast.ImportFrom) and n.level for n in ast.walk(ast.parse(src)))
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


def sample_policies():
    early, donors, held, g, y, core = fixture()
    plans = job.match94(early, donors, held, g, y, core, 47, 1, 1)
    return {k[:-1]: {f: str(v) for f, v in meta.items()} for k, (_, _, meta) in plans.items()}


def test_profile_validator_rejects_noncommon_slots_or_changed_label_cell():
    from phisingml.training.report_094 import check_matches

    policies = sample_policies()
    check_matches(policies)
    policies["FREE"]["slots_sha"] = "changed"
    with pytest.raises(LeakageError, match="slots changed"):
        check_matches(policies)
    policies = sample_policies()
    both = policies["BOTH"]
    both["new_0"] = str(int(both["new_0"]) - 1)
    both["new_1"] = str(int(both["new_1"]) + 1)
    with pytest.raises(LeakageError, match="URL profile"):
        check_matches(policies)


def test_b3_and_w50_have_separate_historical_denominators():
    from phisingml.training.report_094 import historic

    observed = {(x["run"], x["route"]): int(x["n"]) for x in historic()}
    assert observed["083", "W50"] == 10889
    assert observed["083", "B3"] == 10787
    assert observed["091/base", "B3"] == observed["091/base", "W50"] == 3704


def test_shared_group_in_two_roles_is_rejected_even_with_unique_ids():
    early, donors, held, g, y, core = fixture()
    blocks, pop, _ = job.match94(early, donors, held, g, y, core, 47, 1, 3)["PATH3"]
    ids = list(map(str, range(len(g))))
    g[held[-1]] = g[blocks[0][0]]
    with pytest.raises(LeakageError, match="group crosses roles"):
        job.proof94(blocks, pop, ids, g, "revision", 47, 1)


def test_094_offline_replay_and_manifest():
    from phisingml.training.report_094 import check

    check()


def test_094_log_pins_cannot_be_swapped_across_arms():
    from phisingml.training.report_094 import ROOT, audit_log

    records = [json.loads(row) for row in (ROOT / "pins.jsonl").read_bytes().splitlines()]
    pins = {(r["seed"], r["fold"], r["arm"]): r for r in records}
    pins[47, 1, "BOTH1"]["pins"]["W50"] = pins[47, 1, "FREE1"]["pins"]["W50"]
    with pytest.raises(LeakageError, match="log pin mismatch"):
        audit_log(pins)


def test_094_shared_fpr_limit_uses_exact_counts():
    from phisingml.training.report_094 import bad

    assert bad({"fp": "8", "negative": "400"})
    assert not bad({"fp": "8", "negative": "401"})
