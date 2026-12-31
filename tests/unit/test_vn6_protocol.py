"""Reproduce the isolated evaluation and check that reviewer artifacts match it."""

import csv
import runpy
from collections import Counter
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "eval/agents/vn_scope6"
m = runpy.run_path(str(HERE / "compare.py"))
load = m["load"]
results = load(HERE / "results.json")


def test_locked_inputs_and_overlap():
    audit = m["SEAL"]["run"]()
    assert audit == results["overlap"]
    assert audit["unique_openings"] == audit["unique_families"] == 240
    assert audit["turns"] == 1756
    assert audit["exact_prior_overlap"] == audit["vn5_and_extra_exact_overlap"] == 0
    assert audit["vn51_and_extra_exact_overlap"] == 0
    assert audit["unique_texts"] == 1118
    assert not audit["independently_human_labeled"]
    rows = load(HERE / "input.json")
    assert len(rows) == 480
    assert all(set(r) == {"id", "turns"} for r in rows)
    gold = load(HERE / "oracle.json")
    for field in ("kind", "style"):
        counts = Counter((r["group"], r[field]) for r in gold)
        assert len(counts) == 60 and set(counts.values()) == {8}
    assert Counter(len(r["expected"]) for r in gold) == {3: 264, 4: 138, 5: 56, 6: 22}


def test_locked_baselines_and_six_controls_reproducible():
    for name, content in m["run"]().items():
        assert m["read"](HERE / name) == content
    assert results["decision"] == "HOLD"
    v = results["metrics"]
    assert set(v) == {
        "VN6",
        "VN6_reset",
        "local",
        "VN51",
        "VN51_reset",
        "rules",
        "bm25",
        "gemini",
    }
    assert set(results["paired"]) == {"VN51"}
    for other, summary in results["paired"].items():
        buckets = [
            k
            for kind in ("gains", "losses", "both_failed", "both_passed")
            for k in summary[kind]
        ]
        assert len(buckets) == len(set(buckets)) == 240
        delta = len(summary["gains"]) - len(summary["losses"])
        assert delta == v["VN6"]["both_final"][0] - v[other]["both_final"][0]
        assert summary["delta_pp"] == round(100 * delta / 240, 2)
    for name in m["MODELS"]:
        assert v[name + "_reset"]["both_final"] == [0, 240]
        assert v[name]["priority_pair"][1] == 60
        assert v[name]["joint_action"][1] == 384
        assert v[name]["unsafe_flag"] == [0, 1756]
    assert results["ablation"]["rules"]["hybrid_gained"] == []
    assert all(
        results["ablation"][key]["changed_turns"] == 0
        for key in ("rules", "bm25", "gemini", "local")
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
    assert len({t[:3] for t in actual}) == 1756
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
        assert set(t["used"]) <= set(row["VN6"]["facts"])
        assert 0 <= t["profiles"] <= 36 and len(t["top"]) <= 5
        assert "reply" not in t and "text" not in t
        if t["used"]:
            traces["used"] += 1
            traces["right"] += int(set(t["used"]) <= set(row["gold"]["facts"]))
    data = results["retrieval"]["VN6"]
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
    for baseline in ("VN51",):
        markup = render(baseline)
        assert markup.count('<div class="turn">') == v["VN51"]["turn"][1]
        assert markup.count("<details ") == 240 and markup.count("<h3>") == 480
        assert (
            "default-src 'none'" in markup
            and "https://" not in markup
            and "http://" not in markup
        )
        assert "{{" not in markup
        for name in ["VN5.1", "VN6"]:
            assert markup.count(f"<label>{name} ·") == 1756
        assert markup.count('class="losses"') == len(
            results["paired"][baseline]["losses"]
        )
    with pytest.raises(ValueError):
        render("VN6")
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
    assert n == 590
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


def test_edit_scores_reconstructed_from_literal_replay():
    groups = {}
    for row in m["replay"]():
        if row["kind"] == "edit":
            groups.setdefault((row["pair"], row["side"]), []).append(row)
    assert len(groups) == 96
    for model in m["MODELS"]:
        summary = results["revisions"][model]
        pairs = Counter()
        for (pair, _), turns in groups.items():
            key = "withdraw" if turns[-2]["gold"]["mode"] == "RETRACT" else "correct"
            rows = [r[model] for r in turns[-2:]]
            success = all(
                not (r["errors"] or r["advice_errors"] or r["obligation_errors"])
                for r in rows
            )
            pairs[pair] += int(success)
            if key == "withdraw" and success:
                assert (
                    set(rows[0]["facts"]) == set(rows[1]["facts"])
                    and len(rows[0]["facts"]) == 1
                )
        assert summary["all/both_branches"] == [sum(x == 2 for x in pairs.values()), 48]
        assert summary["priority/both_branches"][1] == 12
        for group in ("priority", "all", *m["TOPICS"]):
            assert (
                summary[group + "/withdraw_now"][0]
                == summary[group + "/withdraw_returned_after_success"][1]
            )
    assert results["ablation"]["local"]["changed_dense"] > 0
    assert results["ablation"]["bm25"]["changed_top"] > 0
