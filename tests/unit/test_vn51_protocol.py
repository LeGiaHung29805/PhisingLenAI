"""Reproduce the isolated evaluation and check that reviewer artifacts match it."""

import csv
import runpy
from collections import Counter
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "eval/agents/vn_scope5_1"
m = runpy.run_path(str(HERE / "compare.py"))
load = m["load"]
results = load(HERE / "results.json")


def test_locked_inputs_and_overlap():
    audit = m["SEAL"]["run"]()
    assert audit == results["overlap"]
    assert audit["unique_openings"] == audit["unique_families"] == 240
    assert audit["turns"] == 1752
    assert audit["exact_prior_overlap"] == audit["vn5_and_extra_exact_overlap"] == 0
    assert audit["unique_texts"] == 1116
    assert not audit["independently_human_labeled"]
    rows = load(HERE / "input.json")
    assert len(rows) == 480
    assert all(set(r) == {"id", "turns"} for r in rows)
    gold = load(HERE / "oracle.json")
    for field in ("kind", "style"):
        counts = Counter((r["group"], r[field]) for r in gold)
        assert len(counts) == 60 and set(counts.values()) == {8}
    assert Counter(len(r["expected"]) for r in gold) == {3: 244, 4: 184, 5: 28, 6: 24}


def test_locked_baselines_and_six_controls_reproducible():
    for name, content in m["run"]().items():
        assert m["read"](HERE / name) == content
    assert results["decision"] == "HOLD"
    v = results["metrics"]
    assert set(v) == {
        "VN4",
        "VN4_reset",
        "VN5",
        "VN5_reset",
        "VN51",
        "VN51_reset",
        "rules",
        "bm25",
        "gemini",
    }
    assert set(results["paired"]) == {"VN4", "VN5"}
    for other, summary in results["paired"].items():
        buckets = [
            k
            for kind in ("gains", "losses", "both_failed", "both_passed")
            for k in summary[kind]
        ]
        assert len(buckets) == len(set(buckets)) == 240
        delta = len(summary["gains"]) - len(summary["losses"])
        assert delta == v["VN51"]["both_final"][0] - v[other]["both_final"][0]
        assert summary["delta_pp"] == round(100 * delta / 240, 2)
    for name in m["MODELS"]:
        assert v[name + "_reset"]["both_final"] == [0, 240]
        assert v[name]["priority_pair"][1] == 60
        assert v[name]["joint_action"][1] == 372
        assert v[name]["unsafe_flag"] == [0, 1752]
    assert results["ablation"]["rules"]["hybrid_gained"] == ["INVEST-03"]
    assert all(
        results["ablation"][key]["changed_turns"] == 0 for key in ("bm25", "gemini")
    )


def test_bijection_of_compressed_replay_and_handwritten_data():
    inputs = {r["id"]: r["turns"] for r in load(HERE / "input.json")}
    keys = load(HERE / "oracle.json")
    expected = [
        (g["family"], "AB"[i % 2], j + 1, inputs[g["id"]][j], label)
        for i, g in enumerate(keys)
        for j, label in enumerate(g["expected"])
    ]
    rows = list(m["replay"]())
    actual = [(r["pair"], r["side"], r["turn"], r["text"], r["gold"]) for r in rows]
    assert len({t[:3] for t in actual}) == 1752
    assert expected == actual
    assert {r[v]["reply"] for r in rows for v in m["MODELS"]} == set(
        load(HERE / "replies.json")
    )


def test_only_scoped_ranked_ids_traceable():
    traces = Counter()
    for row in m["replay"]():
        t = row["retrieval"]
        assert (
            set(t["used"]) <= set(t["grounded"]) <= set(t["eligible"]) <= set(t["top"])
        )
        assert set(t["used"]) <= set(row["VN51"]["facts"])
        assert 0 <= t["profiles"] <= 36 and len(t["top"]) <= 5
        assert "reply" not in t and "text" not in t
        if t["used"]:
            traces["used"] += 1
            traces["right"] += int(set(t["used"]) <= set(row["gold"]["facts"]))
    data = results["retrieval"]["VN51"]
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
    render = runpy.run_path(str(HERE / "inspect_cases.py"))["render"]
    for baseline in ("VN4", "VN5"):
        markup = render(baseline)
        assert markup.count('<div class="turn">') == v["VN51"]["turn"][1]
        assert markup.count("<details ") == 240 and markup.count("<h3>") == 480
        assert (
            "default-src 'none'" in markup
            and "https://" not in markup
            and "http://" not in markup
        )
        assert "{{" not in markup
        for name in [baseline, "VN5.1"]:
            assert markup.count(f"<label>{name} ·") == 1752
        assert markup.count('class="losses"') == len(
            results["paired"][baseline]["losses"]
        )
    with pytest.raises(ValueError):
        render("VN51")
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
    assert n == 719
    assignments = Counter(
        name for _, _, versions in forms["examples"]().values() for name in versions
    )
    assert assignments == Counter(dict.fromkeys(m["MODELS"], 480))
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


def test_timing_output_is_aggregate_and_uses_nearest_rank_only():
    measure = runpy.run_path(str(HERE / "measure.py"))
    sample = list(range(1000, 101000, 1000))
    assert measure["summarize"](sample[::-1]) == {
        "n": 100,
        "p50_us": 50,
        "p95_us": 95,
        "p99_us": 99,
    }
    for invalid in ([], [-1], [True]):
        with pytest.raises(ValueError):
            measure["summarize"](invalid)
    for event in (
        "open",
        "socket.connect",
        "subprocess.Popen",
        "os.system",
        "ctypes.dlopen",
    ):
        with pytest.raises(RuntimeError):
            measure["no_io"](event, ())
    recorded = load(HERE / "latency.json")
    assert set(recorded) == {
        "utc",
        "python",
        "platform",
        "scope",
        "warmup",
        "repeats",
        "turns",
        "matched_isolated_output",
        "setup_us",
        "routes",
    }
    assert recorded["matched_isolated_output"] is True
    assert recorded["turns"] == results["overlap"]["turns"]
    assert set(recorded["routes"]) == set(measure["ROUTES"])
    for s in recorded["routes"].values():
        assert set(s) == {"n", "p50_us", "p95_us", "p99_us"}
        assert s["n"] == 4 * recorded["turns"]
        assert 0 <= s["p50_us"] <= s["p95_us"] <= s["p99_us"]
