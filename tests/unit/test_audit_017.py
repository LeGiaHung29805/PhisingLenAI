import csv
import json
from pathlib import Path

import pytest

from phisingml.datasets.audit_017 import filter_rows
from phisingml.training.stage_017 import build


def test_isolate_external():
    frame, stats, _ = filter_rows([
        ("a.example", 1), ("https://a.example", 0), ("http://b.example", 0),
        ("https://c.example",1), ("http://d.example",1), ("http://d.example#frag",0),
        ("https://e.example",1), ("https://e.example",1)
    ], {"a.example"}, set(), {"b.example"}, {"c.example"})
    assert frame.group.tolist() == ["e.example"]
    assert stats["conflicting_keys"] == 1 and stats["duplicate"] == 2
    assert stats["missing_protocol"] == stats["prior_external"] == stats["phresh"] == stats["phishvn_dev"] == 1


def test_inventory_and_offline_staging(tmp_path):
    audit = json.loads(Path("reports/audit-017.json").read_bytes())
    p = audit["phresh"]
    assert sum(v["n"] for v in p["partitions"].values()) == 104827
    assert sum(p["exclusions"][k] for k in ("reserved","overlap","invalid","duplicates_or_conflicts")) + 104827 == 498255
    assert {k.split("/")[0] for k in audit["phishvn"]} == {"train","val"}
    assert sum(n for k,n in audit["phishvn"].items() if "bronze" not in k and k.endswith("phishing/present")) == 0
    for stats in audit["external"].values():
        assert sum(v for k,v in stats.items() if k.startswith("raw_")) == sum(
            v for k,v in stats.items() if not k.startswith("raw_") and k != "groups")
    folder = tmp_path/"job"
    build(folder)
    meta = json.loads((folder/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    assert meta["kernel_sources"] == ["thomastedison/phisinglenai-calibration-016"]
    code = (folder/"evaluate.py").read_text()
    assert ".fit(" not in code and "choose(" not in code and "hold011.npy" not in code
    assert "from phisingml" not in code and "from eval." not in code

def test_frozen_results_and_counts():
    cfg = json.loads(Path("reports/kaggle-016/hyperparameters.json").read_bytes())
    inventory = json.loads(Path("reports/audit-017.json").read_bytes())
    root = Path("reports/kaggle-017")
    result = json.loads((root/"audit.json").read_bytes())
    assert result["hashes"] == inventory["hashes"]
    assert result["thresholds"] == cfg["thresholds"]["primary"]
    assert result["bundle_sha256"] == cfg["bundle_sha256"]
    assert result["cbm_sha"] == cfg["b3"]["cbm_sha"]
    assert result["shap"]["n"] == 100 and result["shap"]["max_error"] < .001
    for model in ("B1","B3"):
        m = result["latency"][model]
        assert m["n"] == 100 and 0 < m["p50_ms"] <= m["p95_ms"]
    with (root/"metrics.csv").open() as f:
        data = list(csv.DictReader(f))
    assert len(data) == 6
    with Path("reports/kaggle-016/metrics.csv").open() as f:
        old = {r["split"]:r for r in csv.DictReader(f) if r["mode"] == "primary"}
    for r in data:
        for k in ("b1","b3"):
            assert float(r[k+"_threshold"]) == result["thresholds"][k]
        tp, fn = int(r["tp"]), int(r["fn"])
        assert tp/(tp+fn) == pytest.approx(float(r["recall"]))
        if r["purpose"] == "replay":
            split = {"B1":"pilot","B3":"pilot-full","fallback":"pilot-fallback","B3+B1":"pilot-route"}[r["model"]]
            assert all(r[k] == old[split][k] for k in ("tp","fn","n","split_hash"))
            assert all(float(r[k]) == float(old[split][k]) for k in ("fp","tn"))
            continue
        meta = inventory["external"][r["source"]]
        assert tp+fn == meta["kept_1"]
        assert int(r["n"]) == meta["kept_0"] + meta["kept_1"]
        assert float(r["groups"]) == meta["groups"]
        assert float(r["recall_low"]) <= float(r["recall"]) <= float(r["recall_high"])
        if r["source"] == "rmit":
            assert all(not r[k] for k in ("fp","tn","fpr","precision","macro_f1","roc_auc"))
        else:
            assert r["source"] == "uci"
            assert float(r["fp"]) + float(r["tn"]) == meta["kept_0"]
            assert float(r["fp"])/meta["kept_0"] == pytest.approx(float(r["fpr"]))
            assert float(r["fpr_low"]) <= float(r["fpr"]) <= float(r["fpr_high"])
