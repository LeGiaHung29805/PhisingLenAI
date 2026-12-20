import csv
import json
from pathlib import Path
import runpy

import numpy as np
from scipy.sparse import csr_matrix

from phisingml.datasets.pairs_019 import pair, url_features
from phisingml.training.stage_019 import build


def test_root_pair_and_matching(tmp_path):
    assert pair("https://Example.org#ignore") == ("https://example.org", "https://example.org/")
    assert pair("https://example.org/")[1] == "https://example.org"
    for url in ("http://example.org", "https://example.org/a", "https://example.org/?a=b"):
        assert pair(url) is None
    folder = tmp_path / "job"
    build(folder)
    meta = json.loads((folder/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"]
    script = (folder/"train.py").read_text()
    assert ".fit(" not in script
    job = runpy.run_path(str(folder/"train.py"))
    a = np.asarray([url_features(u) for u in pair("https://example.org")])
    x = csr_matrix([[1, 0], [1, 0]])
    assert list(a[:, 3]) == [0, 1]
    fp = list(job["fingerprint"](x, a, [0, 0]))
    assert fp[0] != fp[1]
    assert fp[0] != next(job["fingerprint"](x, a, [1, 1]))
    assert job["counts"](np.array([1]), np.array([True]))["fpr"] is None


def read(name):
    with Path("reports/kaggle-019",name+".csv").open() as f:
        return list(csv.DictReader(f))


def test_diagnostic_replay_and_pairs():
    cross = read("cross")
    assert len(cross) == 16
    for row in read("metrics"):
        src, v = row["source"], row["version"]
        if src == "validation":
            assert float(row["fp"]) <= 46
        if src == "rmit":
            assert not row["fpr"]
        if row["component"] != "combined":
            continue
        swaps = [r for r in cross if r["source"] == src and r["score_version"] == r["threshold_version"] == v]
        assert len(swaps) == 1
        for k in ("tp", "fp", "tn", "fn"):
            assert row[k] == swaps[0][k]
        slices = [r for r in read("strata") if r["source"] == src and r["version"] == v and r["axis"] == "path"]
        assert sum(int(r["n"]) for r in slices) == int(row["n"])
        if src == "uci":
            assert int(float(row["fp"])) == {"016":50709,"018":58989}[v]
    for r in read("pairs"):
        assert int(r["before"]) + int(r["up"]) - int(r["down"]) == int(r["after"])
        assert int(r["up"]) + int(r["down"]) <= int(r["n"])
