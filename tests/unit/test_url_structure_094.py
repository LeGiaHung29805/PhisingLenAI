import ast
from collections import Counter
import json
import symtable

import numpy as np
import pytest

from phisingml.training.leakage_guard import LeakageError
from phisingml.training.stage_094 import build
from phisingml.training import url_structure_094 as job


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
