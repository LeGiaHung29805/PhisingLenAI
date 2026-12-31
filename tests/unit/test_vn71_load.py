"""Small deterministic checks for the separate long running load trial."""

import json
import runpy
from collections import Counter
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "eval/agents/vn_scope7_1"
lab = runpy.run_path(str(HERE / "load_sessions.py"))


@pytest.fixture(scope="module")
def panel():
    return lab["corpus"]()


def test_load_is_interleaved_but_does_not_inflate_the_language_benchmark(panel):
    dialogs, ref, detail = panel
    assert (len(dialogs), len(ref), len(detail)) == (492, 492, 12)
    assert sum(map(len, dialogs[:480])) == 2310
    assert set(map(len, dialogs[480:])) == {4}
    assert Counter(r["topic"] for r in detail) == {"INVEST": 4, "JOB": 4, "RECOVERY": 4}
    assert [r for r in detail if r["misses"]] == [
        {
            "probe": 4,
            "topic": "INVEST",
            "misses": [{"turn": 4, "topic": "INVEST", "mode": "CLARIFY", "facts": []}],
        }
    ]
    one, two, probes = [], [], []
    for owner in range(480):
        (i,) = lab["assignment"](owner, False)
        j, k = lab["assignment"](owner, True)
        assert (
            i != j
            and i // 2 == j // 2
            and (i, j, k)
            == (
                *lab["assignment"](owner + 480, False),
                *lab["assignment"](owner + 480, True),
            )
        )
        assert dialogs[i][:-2] == dialogs[j][:-2]
        assert dialogs[i][-2] != dialogs[j][-2] and dialogs[i][-1] == dialogs[j][-1]
        one.append(i)
        two.append(j)
        probes.append(k)
    assert sorted(one) == sorted(two) == list(range(480))
    assert Counter(probes) == dict.fromkeys(range(480, 492), 40)


def test_eight_round_denominators(panel):
    dialogs, _, _ = panel
    totals = []
    for n in lab["SIZES"]:
        for multi in (False, True):
            mix = Counter(
                i for owner in range(n) for i in lab["assignment"](owner, multi)
            )
            assert sum(c for i, c in mix.items() if i >= 480) == int(multi) * n
            totals.append(
                (sum(mix.values()), sum(c * len(dialogs[i]) for i, c in mix.items()))
            )
    assert totals == [
        (100, 481),
        (200, 881),
        (1000, 4816),
        (2000, 8816),
        (10000, 48126),
        (20000, 88126),
        (100000, 481250),
        (200000, 881250),
    ]
    assert sum(n for n, _ in totals) == 333300


def test_histograms_merge_counts_not_means_of_tail_latencies():
    waves = [
        {
            "boot_us": [200000, 300000],
            "seconds": 1.2,
            "hist": {"first": {"1100": 1}, "later": {"1000": 98}},
            "changed": {"2": 1},
        },
        {
            "boot_us": [400000, 500000],
            "seconds": 0.8,
            "hist": {"first": {"20000": 1}, "later": {}},
            "changed": {"2": 2, "3": 1},
        },
    ]
    result = lab["combine"](waves, 20, False)
    assert result["turns"] == 100
    assert result["step"] == {"n": 100, "p50_ms": 1.0, "p95_ms": 1.0, "p99_ms": 1.1}
    assert result["changed_dialogues"] == 4 and result["changed_indices"] == {
        "2": 3,
        "3": 1,
    }
    assert result["first_window"]["p50_ms"] == 1.1
    assert result["worker_boot"]["p95_ms"] == 500
    assert result["turns_per_second_including_setup"] == 50


def test_small_interleaved_wave_matches_isolation_and_detects_poisoned_reference(panel):
    dialogs, ref, _ = panel
    idx, probe = lab["assignment"](0, True)
    wrong = list(ref)
    wrong[probe] = "x" * 64
    result = lab["wave"](0, 17, True, 1, dialogs, wrong)
    assert result["changed"] == {probe: 2} and idx not in result["changed"]
    assert sum(result["hist"]["later"].values()) == sum(
        len(dialogs[i]) for i in lab["assignment"](16, True)
    )
    assert len(result["boot_us"]) == 1 and result["boot_us"][0] > 0


@pytest.mark.parametrize("corrupt", ["drop", "timing"])
def test_dropped_receipts_and_dropped_timings_are_detected(corrupt, monkeypatch):
    def fake(payload):
        return {
            "counts": [] if corrupt == "drop" else [[33, "ref", 1]],
            "hist": {"first": {}, "later": {}},
            "boot_us": 1,
        }

    wave = lab["wave"]
    monkeypatch.setitem(wave.__globals__, "launch", fake)
    with pytest.raises(
        ValueError,
        match="lost or duplicated" if corrupt == "drop" else "missing timings",
    ):
        wave(0, 1, False, 1, [["a"]] * 492, ["ref"] * 492)


@pytest.mark.parametrize("field", ["key", "signature", "check", "timing"])
def test_resume_rejects_changed_checkpoint(panel, tmp_path, monkeypatch, field):
    run = lab["run"]
    monkeypatch.setitem(run.__globals__, "corpus", lambda: panel)

    def fake(*_args):
        return {
            "boot_us": [500],
            "seconds": 1.0,
            "hist": {"first": {1000: 4}, "later": {}},
            "changed": {},
        }

    monkeypatch.setitem(run.__globals__, "wave", fake)
    orig = run(tmp_path, 1, [1])
    monkeypatch.setitem(
        run.__globals__, "wave", lambda *_: pytest.fail("must reuse checkpoints")
    )
    assert run(tmp_path, 1, [1]) == orig
    path = tmp_path / "1-1-0-1.json"
    raw = json.loads(path.read_text(encoding="utf8"))
    if field == "timing":
        raw["result"]["seconds"] = 0.1
    else:
        raw[field] = "incorrect"
        if field != "check":
            raw.pop("check")
            raw["check"] = lab["token"](raw)
    path.write_text(json.dumps(raw), encoding="utf8")
    with pytest.raises(ValueError, match="wrong load checkpoint"):
        run(tmp_path, 1, [1])


def test_published_load_report_is_complete_and_contains_only_aggregates(panel):
    report = json.loads((HERE / "session-load.json").read_text(encoding="utf8"))
    dialogs, _, probes = panel
    assert report["scope"] == "OFFLINE_INTERLEAVED_AGENT_ONLY"
    assert report["probes"] == probes
    assert report["workers"] == 3 and report["window_per_worker"] == 16
    assert report["wave_owners"] == 5000 and len(report["rounds"]) == 8
    assert sum(r["waves"] for r in report["rounds"]) == 48
    assert sum(r["turns"] for r in report["rounds"]) == 1513746
    assert sum(r["sessions"] for r in report["rounds"]) == 333300
    for i, r in enumerate(report["rounds"]):
        n = lab["SIZES"][i // 2]
        assert r["owners"] == n and r["sessions"] == n * (1 + i % 2)
        assert r["additional_probe_sessions"] == n * (i % 2)
        assert r["turns"] == sum(
            len(dialogs[j])
            for owner in range(n)
            for j in lab["assignment"](owner, bool(i % 2))
        )
        assert r["changed_indices"] == {} and r["changed_dialogues"] == 0
        assert (
            r["step"]["n"]
            == r["first_window"]["n"] + r["subsequent"]["n"]
            == r["turns"]
        )
        assert r["worker_boot"]["n"] == 3 * r["waves"]
        assert r["turns_per_second_including_setup"] == round(
            r["turns"] / r["elapsed_s"], 2
        )
        for stage in ("first_window", "subsequent", "step", "worker_boot"):
            series = r[stage]
            assert 0 < series["p50_ms"] <= series["p95_ms"] <= series["p99_ms"]
    for key in (
        "text",
        "reply",
        "owner_id",
        "request_id",
        "url",
        "prompt",
        "hist",
        "trace_id",
    ):
        assert '"' + key + '":' not in json.dumps(report)


def test_action_measurement_counts_unique_probes_and_keeps_the_investment_miss():
    audit = runpy.run_path(str(HERE / "check_load_actions.py"))
    result = audit["run"]()
    assert result == audit["load"](audit["TARGET"])
    assert (
        result["decision"] == "HOLD"
        and result["publishable"] == result["providers"] == 0
    )
    models = result["models"]
    for version, n in (("VN51", 33), ("VN7", 39), ("VN71", 41)):
        counts = models[version]["totals"]["ALL"]
        assert (counts["dialogs"], counts["turns"], counts["required"]) == (12, 48, 42)
        assert (counts["fallback"], counts["fallback_ok"], counts["matched"]) == (
            6,
            6,
            n,
        )
    current = models["VN71"]
    total = current["totals"]["ALL"]
    assert (total["direct_draft"], total["context"], total["gap"]) == (10, 26, 5)
    (missed,) = current["mismatches"]
    assert (missed["probe"], missed["turn"], missed["mode"]) == (4, 4, "CLARIFY")
    assert "missing:FEE_DEDUCT:terms" in missed["obligation_errors"]


def test_correct_load_code_without_action_does_not_receive_credit():
    audit = runpy.run_path(str(HERE / "check_load_actions.py"))
    cases = [{"topic": "INVEST", "turns": [{"mode": "ANSWER", "facts": ["DISPLAY"]}]}]
    bad = {
        "topic": "INVEST",
        "mode": "ANSWER",
        "facts": ["DISPLAY"],
        "reply": "Bạn chưa thấy khoản rút về tài khoản.",
    }
    output = audit["evaluate"](cases, {"1": [bad]}, audit["EVIDENCE"]["bindings"]())
    assert output["totals"]["ALL"]["matched"] == 0
    assert output["mismatches"][0]["obligation_errors"]
