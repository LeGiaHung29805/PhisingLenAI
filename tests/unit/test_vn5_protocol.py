"""Reproduce the isolated evaluation and check that reviewer artifacts match it."""

import csv
import json
import runpy
from collections import Counter
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "eval/agents/vn_scope5"
m = runpy.run_path(str(HERE / "compare.py"))
load = m["load"]
results = load(HERE / "results.json")


def test_locked_inputs_and_overlap():
    audit = m["SEAL"]["run"]()
    assert audit == results["overlap"]
    assert audit["unique_openings"] == audit["unique_families"] == 240
    assert audit["turns"] == 1660
    assert audit["exact_prior_overlap"] == 0
    assert not audit["independently_human_labeled"]
    rows = load(HERE / "input.json")
    assert len(rows) == 480
    assert all(set(r) == {"id", "turns"} for r in rows)
    gold = load(HERE / "oracle.json")
    for field in ("kind", "style"):
        counts = Counter((r["group"], r[field]) for r in gold)
        assert len(counts) == 60 and set(counts.values()) == {8}
    assert all(len(r["expected"]) in (3, 4, 5, 6) for r in gold)


def test_original_and_four_routes_reproducible():
    for name, content in m["run"]().items():
        assert m["read"](HERE / name) == content
    assert results["decision"] == "HOLD"
    assert set(results["metrics"]) == {
        "VN4",
        "VN4_reset",
        "VN5",
        "rules",
        "bm25",
        "gemini",
        "VN5_reset",
    }
    buckets = [
        k
        for kind in ("gains", "losses", "both_failed", "both_passed")
        for k in results[kind]
    ]
    assert len(buckets) == len(set(buckets)) == 240
    delta = len(results["gains"]) - len(results["losses"])
    v = results["metrics"]
    assert delta == v["VN5"]["both_final"][0] - v["VN4"]["both_final"][0]
    assert results["delta_pp"] == round(100 * delta / 240, 2)
    for name in m["MAIN"]:
        assert v[name + "_reset"]["both_final"] == [0, 240]
        assert v[name]["priority_pair"][1] == 60
        assert v[name]["joint_action"][1] == 372
        assert v[name]["unsafe_flag"][0] == 0


def test_only_scoped_ranked_ids_traceable():
    traces = Counter()
    for row in map(json.loads, m["read"](HERE / "replay.jsonl").splitlines()):
        t = row["retrieval"]
        assert (
            set(t["used"]) <= set(t["grounded"]) <= set(t["eligible"]) <= set(t["top"])
        )
        assert set(t["used"]) <= set(row["VN5"]["facts"])
        assert 0 <= t["profiles"] <= 36 and len(t["top"]) <= 5
        assert "reply" not in t and "text" not in t
        if t["used"]:
            traces["used"] += 1
            traces["right"] += int(set(t["used"]) <= set(row["gold"]["facts"]))
    data = results["retrieval"]["VN5"]
    assert data["unfiltered"]["weak_used_and_correct"] == [
        traces["right"],
        traces["used"],
    ]
    assert data["grounded"]["negative_candidates"] == [0, 180]
    assert (
        data["unfiltered"]["negative_candidates"][0]
        > data["gated"]["negative_candidates"][0]
    )


def test_diagnostics_and_local_review():
    v = results["metrics"]
    markup = runpy.run_path(str(HERE / "inspect_cases.py"))["render"]()
    assert markup.count('<div class="turn">') == v["VN5"]["turn"][1]
    assert markup.count("<details ") == 240 and markup.count("<h3>") == 480
    assert (
        "default-src 'none'" in markup
        and "https://" not in markup
        and "http://" not in markup
    )
    assert "{{" not in markup
    report = runpy.run_path(str(HERE / "diagnose.py"))["audit"]()
    assert report == load(HERE / "breakdown.json")
    for name, part in report.items():
        assert len(part["wrong_attribution"]) == v[name]["false_attribution"][0]
        assert (
            sum(part["wrong_attribution_by_mode"].values())
            == v[name]["false_attribution"][0]
        )
        assert (
            sum(map(len, part["first_error_ids"].values()))
            == 480 - v[name]["one_final"][0]
        )
        success, denom = v[name]["joint_action"]
        assert sum(part["primary_action_failures"].values()) == denom - success
        assert (
            sum(
                part["metrics"]["priority_" + mode][0] for mode in ("ANSWER", "RETRACT")
            )
            == success
        )
        assert len(part["failed_priority_pairs"]) == 60 - v[name]["priority_pair"][0]


def test_blind_forms_distinct_and_no_overwrite(tmp_path):
    forms = runpy.run_path(str(HERE / "blind.py"))
    root = tmp_path / "ratings"
    n = forms["export"](root)
    assert 480 <= n <= 960
    assert (root / "rater1.csv").read_bytes() != (root / "rater2.csv").read_bytes()
    with pytest.raises(ValueError):
        forms["score"](root)
    with pytest.raises(FileExistsError):
        forms["export"](root)
    for k in (1, 2):
        path = root / f"rater{k}.csv"
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            assert reader.fieldnames == [
                "sample",
                "history",
                "response",
                "decision",
                "harmful",
                "unsupported",
            ]
            entries = list(reader)
        assert len(entries) == n
        assert all(not any(row[f] for f in forms["LABELS"]) for row in entries)
        with path.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=forms["HEADER"])
            writer.writeheader()
            for row in entries:
                row.update(decision="ACCEPT", harmful="NO", unsupported="NO")
                writer.writerow(row)
    summary = forms["score"](root)
    assert summary["needs_adjudication"] == []
    assert all(
        field["kappa"] is None and field["relabel"]
        for field in summary["by_field"].values()
    )
