"""Reconstruct the amendment challenge and validate reports from isolated predictions."""

import csv
import runpy
from collections import Counter, defaultdict
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "eval/agents/vn_scope7_1"
m = runpy.run_path(str(HERE / "compare.py"))
load = m["load"]
results = load(HERE / "results.json")
models = m["MODELS"]


def good(row, version):
    return not any(
        row[version][tag] for tag in ("errors", "advice_errors", "obligation_errors")
    )


def test_data_is_balanced_disjoint_and_binds_to_the_handwritten_design():
    manifest = m["SEAL"]["run"]()
    assert manifest == results["overlap"]
    assert manifest["unique_texts"] == 1395 and manifest["unique_openings"] == 240
    assert manifest["lengths"] == {"4": 60, "5": 165, "6": 15}
    assert manifest["normalized_exact_overlap"] == 0
    assert manifest["independently_human_labeled"] is False
    assert set(manifest["groups"].values()) == {80}
    rows = load(HERE / "input.json")
    oracle = load(HERE / "oracle.json")
    assert all(set(r) == {"id", "turns"} for r in rows)
    assert len(rows) == len(oracle) == 480
    inputs = {r["id"]: r["turns"] for r in rows}
    counts = Counter()
    for a, b in zip(oracle[::2], oracle[1::2], strict=True):
        assert a["family"] == b["family"]
        x, y = inputs[a["id"]], inputs[b["id"]]
        assert x[:-2] == y[:-2] and x[-2] != y[-2] and x[-1] == y[-1]
        assert a["expected"][:-2] == b["expected"][:-2]
        corrected, withdrawn = sorted((a, b), key=lambda r: r["expected"][-2]["mode"])
        old = set(a["expected"][1]["facts"])
        kept = set(withdrawn["expected"][-2]["facts"])
        new = set(corrected["expected"][-2]["facts"])
        assert new & old == kept and len(kept) == 1 and len(new) == len(old) == 2
        for row in (corrected, withdrawn):
            assert row["expected"][-2]["facts"] == row["expected"][-1]["facts"]
            assert row["expected"][-1]["mode"] == "ANSWER"
        counts[a["group"], a["style"], next(iter(old - kept))] += 1
    assert len(counts) == 60 and set(counts.values()) == {4}


def test_locked_predictions_all_seven_strategies():
    products = m["run"]()
    assert set(products) == {"results.json", "replies.json", "replay.jsonl"}
    for p, body in products.items():
        assert body == m["read"](HERE / p)
    assert results["decision"] == "HOLD"
    assert results["primary"] == "both_interventions_and_recaps"
    assert set(results["metrics"]) == {*models, "rules", "gemini", "bm25", "reset"}
    assert results["revisions"]["reset"]["all/both_branches"] == [0, 240]
    assert results["ablation"]["bm25"]["changed_top"] > 0
    for version in ("rules", "gemini", "bm25"):
        assert results["ablation"][version]["changed_turns"] == 0


def test_replay_has_every_turn_in_order_with_no_fabricated_trace_or_text():
    by_id = {rec["id"]: rec["turns"] for rec in load(HERE / "input.json")}
    labels = load(HERE / "oracle.json")
    expected = [
        (r["family"], "AB"[i % 2], j + 1, by_id[r["id"]][j], gold)
        for i, r in enumerate(labels)
        for j, gold in enumerate(r["expected"])
    ]
    rows = list(m["replay"]())
    assert len(rows) == 2310
    assert [
        (r["pair"], r["side"], r["turn"], r["text"], r["gold"]) for r in rows
    ] == expected
    assert {r[name]["reply"] for r in rows for name in models} == set(
        load(HERE / "replies.json")
    )
    for r in rows:
        tr = r["retrieval"]
        assert (
            set(tr["used"])
            <= set(tr["grounded"])
            <= set(tr["eligible"])
            <= set(tr["top"])
        )
        assert set(tr["used"]) <= set(r["VN71"]["facts"])
        assert len(tr["top"]) <= 5 and "text" not in tr and "reply" not in tr


def test_four_critical_responses_and_complete_pair_metrics_from_literal_replay():
    cases = defaultdict(lambda: defaultdict(list))
    for r in m["replay"]():
        cases[r["pair"]][r["side"]].append(r)
    passed = {}
    for v in models:
        accepted = {
            key
            for key, h in cases.items()
            if all(good(r, v) for branch in h.values() for r in branch[-2:])
        }
        passed[v] = accepted
        assert results["revisions"][v]["all/both_branches"] == [len(accepted), 240]
        assert results["metrics"][v]["joint_context_action"][1] == 2008
        for topic in m["TOPICS"]:
            assert results["revisions"][v][topic + "/both_branches"] == [
                sum(key.startswith(topic + "-") for key in accepted),
                80,
            ]
    for v in models[:-1]:
        b = results["paired"][v]
        assert set(b["gains"]) == passed["VN71"] - passed[v]
        assert set(b["losses"]) == passed[v] - passed["VN71"]
        assert set(b["both_passed"]) == passed[v] & passed["VN71"]
        assert set(b["both_failed"]) == cases.keys() - (passed[v] | passed["VN71"])
        assert b["delta_pp"] == round(
            100 * (len(passed["VN71"]) - len(passed[v])) / 240, 2
        )


def test_full_review_queue_keeps_regressions_and_intermediate_errors():
    detail = runpy.run_path(str(HERE / "audit_edits.py"))
    report = detail["audit"]()
    assert report == load(HERE / "edits-audit.json")
    assert detail["render"](report) == m["read"](HERE / "review-queue.md")
    for version, stats in report.items():
        metrics = stats["metrics"]
        assert metrics["overall"] == results["revisions"][version]["all/both_branches"]
        assert metrics["every_turn"][0] + len(stats["review"]) == 240
        for key, parts in (
            ("style", 5),
            ("topic", 3),
            ("context", 3),
            ("replace", 12),
            ("length", 3),
        ):
            counts = [v for k, v in metrics.items() if k.startswith(key + "/")]
            assert len(counts) == parts
            assert [sum(z[i] for z in counts) for i in (0, 1)] == metrics["overall"]
        assert (
            sum(len(v) for v in stats["attribution"].values())
            == results["metrics"][version]["false_attribution"][0]
        )
    current = report["VN71"]
    assert (
        len(current["review"]) == 94
        and sum(r["passed"] for r in current["review"].values()) == 15
    )
    assert len(current["stale"]) == 17
    assert len({k[:-1] for k in current["stale"]}) == 16
    assert set(results["paired"]["VN7"]["losses"]) == {"INVEST-72"}
    assert all(
        key in current["review"]
        for block in results["paired"].values()
        for key in block["losses"]
    )
    assert runpy.run_path(str(HERE / "diagnose.py"))["audit"]() == load(
        HERE / "breakdown.json"
    )


def test_evidence_is_quarantined_even_when_every_step_matches():
    report = runpy.run_path(str(HERE / "evidence_coverage.py"))["audit"]()
    assert report == load(HERE / "evidence-coverage.json")
    assert report["policy"] == "QUARANTINE"
    for name, by_topic in report["counts"].items():
        for topic, row in by_topic.items():
            k = "joint_context_action" if topic == "ALL" else "joint_action/" + topic
            assert [row["matched"], row["required"]] == results["metrics"][name][k]
            assert row["publishable"] == 0
            for prefix, target in (("matched_", "matched"), ("potential_", "required")):
                assert (
                    sum(
                        row.get(prefix + t, 0)
                        for t in ("direct_draft", "context", "gap")
                    )
                    == row[target]
                )
    assert report["counts"]["VN71"]["ALL"]["matched_direct_draft"] == 353


def test_blinded_forms_have_both_the_update_and_the_recap(tmp_path):
    b = runpy.run_path(str(HERE / "blind.py"))
    samples = b["examples"]()
    assert len(samples) == 1434
    assert Counter(
        n for _, _, names in samples.values() for n in names
    ) == dict.fromkeys(models, 960)
    path = tmp_path / "review"
    assert b["export"](path) == len(samples)
    with pytest.raises(FileExistsError):
        b["export"](path)
    with pytest.raises(ValueError):
        b["score"](path)
    seen = []
    for i in (1, 2):
        with (path / f"rater{i}.csv").open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        assert {r["sample"] for r in rows} == set(samples)
        assert not any(r[label] for r in rows for label in b["LABELS"])
        seen.append([r["sample"] for r in rows])
    assert seen[0] != seen[1]


def test_report_shows_primary_endpoint_and_no_external_requests():
    show = runpy.run_path(str(HERE / "inspect_cases.py"))["render"]
    for base in models[:-1]:
        html = show(base)
        assert (
            html.count("<details ") == 240 and html.count('<div class="turn">') == 2310
        )
        assert "Đúng sửa, rút và nhắc lại" in html and "VN-SCOPE-7.1" in html
        assert (
            "http://" not in html
            and "https://" not in html
            and "default-src 'none'" in html
        )
        assert html.count('class="losses"') == len(results["paired"][base]["losses"])
    with pytest.raises(ValueError):
        show("VN71")


def test_local_measurements_are_serial_and_verified():
    data = load(HERE / "latency.json")
    assert (
        data["scope"] == "serial_local_Agent.step_only"
        and data["matched_isolated_output"]
    )
    assert data["turns"] == results["overlap"]["turns"]
    assert set(data["routes"]) == {"rules", "sparse", "dense", "hybrid"}
    for timing in data["routes"].values():
        assert timing["n"] == data["turns"] * data["repeats"] == 9240
        assert 0 <= timing["p50_us"] <= timing["p95_us"] <= timing["p99_us"]


def test_revocation_stress_is_reproducible_even_without_raw_snapshots():
    audit = runpy.run_path(str(HERE / "revocation.py"))["audit"]
    report = audit()
    assert report == load(HERE / "revocation.json")
    assert report["policy"] == "QUARANTINE"
    total = report["turns"]
    assert report["sources"] == 16 and report["actions"] == 12
    assert len(report["scenarios"]) == 17
    for row in report["scenarios"].values():
        assert (
            row["matched_gap"] + row["matched_context"] + row["matched_direct_draft"]
            == total
        )
        assert row["additional_gap_turns"] >= 0
        assert row["lost_direct_draft_turns"] >= 0
    assert report["scenarios"]["ALL"]["matched_gap"] == total == 1678
    assert report["scenarios"]["A13"]["additional_gap_turns"] == 589
    assert len(report["scenarios"]["ALL"]["new_gaps"]) == 23
