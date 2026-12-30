"""The benchmark itself must fail on leakage, incomplete pairs and weak evidence."""

import hashlib
import json
import subprocess
import sys
from copy import deepcopy

import pytest

from eval.agents.v1_quality import contract as c
from eval.agents.v1_quality import diagnose, measure
from eval.agents.v1_quality.__main__ import errors, guided_errors, offline

BASE = c.HERE / "baseline"


@pytest.fixture(scope="module")
def run():
    return c.read(BASE / "result.json")


def test_frozen_inputs():
    inputs, gold, dialogs, labels, refs = c.validate()
    assert sum(len(r["turns"]) for r in inputs) == 3022
    assert len(gold) == 480
    assert len(dialogs) == len(labels) == 72
    assert len(refs) == 24


def test_detect_drift(monkeypatch, tmp_path):
    altered = tmp_path / "lock.json"
    altered.write_text('{"n": 1, "n": 2}')
    with pytest.raises(ValueError, match="Duplicate"):
        c.read(altered)
    monkeypatch.setattr(c, "LOCKED", c.LOCKED[:-1])
    with pytest.raises(ValueError, match="drift"):
        c.validate()


def test_reject_unpaired_or_contaminated():
    inputs, gold, dialogs, labels, _ = c.validate()
    inputs[0]["turns"][-1] = "Khác cặp"
    with pytest.raises(ValueError, match="Broken contrast"):
        c.validate_archive(inputs, gold)
    dialogs["J01a"]["deltas"] = labels["J01a"]["deltas"]
    with pytest.raises(ValueError, match="non-input"):
        c.validate_guided(dialogs, labels)


def test_transition_preserves_other_slot_and_suppresses_removed():
    state = c.transition("JOB", {}, ["UNPAID", "SAME"])
    changed = c.transition("JOB", state, ["PART_PAID", "-SAME"])
    assert state == {0: "UNPAID", 1: "SAME"}
    assert changed == {0: "PART_PAID", 1: None}
    assert measure.expected_plan("JOB", changed)["options"] == []
    assert measure.expected_plan("JOB", {0: "PART_PAID"})["options"] == [
        "CHANGED",
        "SAME",
    ]
    assert measure.expected_plan("JOB", {1: None})["question"] == "v1-withdrawn"


@pytest.mark.parametrize(
    "edits", [["-PART_PAID"], ["DISPLAY"], ["UNPAID"], ["PART_PAID", "-UNPAID"]]
)
def test_forbid_wrong_previous_topic_or_double_write(edits):
    with pytest.raises(ValueError):
        c.transition("JOB", {0: "UNPAID"}, edits)


def test_context_alone_is_insufficient():
    y = {
        "topic": "JOB",
        "facts": ["UNPAID"],
        "keep": "UNPAID",
        "old": "CHANGED",
        "branch": "withdraw",
    }
    result = {
        "topic": "JOB",
        "facts": ["UNPAID"],
        "mode": "ANSWER",
        "reply": "Tôi hiểu rồi.",
    }
    mark = measure.grade(y, result, 1)
    assert mark["context"] and not mark["action"] and not mark["joint"]
    assert not measure.grade(y, result, 0)["context"]
    result["facts"] = ["CHANGED"]
    assert {"STALE", "KEEP_LOST"} <= set(measure.grade(y, result, 1)["flags"])


def test_source_must_be_complete_unique_and_visible():
    y = {"topic": "JOB", "facts": ["SAME"]}
    line = "Kiểm tra nguồn."
    digest = hashlib.sha256(line.encode()).hexdigest()
    loc = {"source": "u", "block": 1, "begin": 0, "end": 2, "span_sha256": "a"}
    item = {
        "code": "SAME",
        "step": "limit",
        "action_sha256": digest,
        "level": "DIRECT_DRAFT",
        "locator": loc,
        "payload": "b",
        "additional": [{"locator": dict(loc, source="v"), "payload": "c"}],
    }
    anchors = {
        "SAME.limit": {
            "topic": "JOB",
            "action": digest,
            "level": "DIRECT_DRAFT",
            "spans": [["u", 1, 0, 2, "a", "b"], ["v", 1, 0, 2, "a", "c"]],
        }
    }
    out = {"topic": "JOB", "reply": line, "review": [item]}

    def check(o):
        return measure.bindings(y, o, anchors)["direct"]

    assert check(out)
    assert not check(dict(out, reply="Nội dung khác."))
    assert not check(dict(out, review=[item, item]))
    for change in (
        {"additional": []},
        {"payload": "x"},
        {"level": "SYNTHESIS"},
        {"locator": dict(loc, begin=1)},
        {"action_sha256": "bad"},
    ):
        assert not check(dict(out, review=[dict(item, **change)]))


def test_skip_vs_repeated_question():
    case = {
        "topic": "JOB",
        "confirmed": ["SAME"],
        "turns": [{"accept": False}, {"accept": True}],
    }
    label = {
        "voice": "Bắc",
        "focus": "từ chối",
        "deltas": [["PART_PAID"], ["PART_PAID"]],
    }
    seq = [
        {"proposal": ["PART_PAID"], "plan": measure.expected_plan("JOB", {1: "SAME"})}
    ] * 2
    stats, cards = measure.aggregate_guided(
        {"J01a": case}, {"J01a": seq}, {"J01a": label}
    )
    assert stats["slices"]["all"]["repeat"] == 1
    assert cards["J01a"]["marks"][0]["correct"]
    assert not cards["J01a"]["marks"][1]["correct"]


def test_baseline_consistency(run):
    assert run["benchmark"] == c.hash_file(c.HERE / "benchmark.lock.json")
    assert run["gates"] == measure.gates(run)
    assert c.read(BASE / "summary.json") == {
        k: v for k, v in run.items() if k != "cases"
    }
    assert errors(run) == (BASE / "errors.csv").read_text(encoding="utf8")
    assert guided_errors(run) == (BASE / "guided-errors.csv").read_text(encoding="utf8")
    assert len(errors(run).splitlines()) == 130
    assert len(guided_errors(run).splitlines()) == 23
    diagnostics = c.read(BASE / "diagnostics.json")
    assert diagnostics["result_sha256"] == c.hash_file(BASE / "result.json")
    *_, gold, _, _, anchors = c.validate()
    counts = diagnose.ceiling(gold, anchors, run["cases"]["archive"])
    assert counts["archive_only"] == diagnostics["archive_only"]
    assert counts["archive_only"]["eligible"] == 240


def test_comparison_family_cluster_and_regressions(run):
    after = deepcopy(run)
    key = next(
        k
        for k, r in after["cases"]["archive"].items()
        if r["marks"][-1]["joint"]
        and all(
            m["joint"]
            for record in after["cases"]["archive"].values()
            if record["family"] == r["family"]
            for m in record["marks"]
        )
    )
    after["cases"]["archive"][key]["marks"][-1]["joint"] = False
    ui = next(k for k, r in after["cases"]["guided"].items() if r["complete"])
    after["cases"]["guided"][ui]["complete"] = False
    delta = measure.compare(run, after)
    assert (delta["losses"], delta["wins"], delta["ties"]) == (1, 0, 239)
    assert delta["delta_pp"] == -0.417
    assert delta["final_regressions"] == [key] and delta["guided_regressions"] == [ui]
    after["sources"] = None
    with pytest.raises(ValueError, match="Incompatible"):
        measure.compare(run, after)


@pytest.mark.parametrize(
    "event", ["socket.connect", "socket.getaddrinfo", "subprocess.Popen", "os.system"]
)
def test_block_network_and_external_programs(event):
    with pytest.raises(RuntimeError):
        offline(event, ())


def test_cli_without_sources_does_not_certify_evidence(tmp_path):
    out = tmp_path / "report"
    cmd = [
        sys.executable,
        "-X",
        "utf8",
        "-m",
        "eval.agents.v1_quality",
        "--out",
        str(out),
        "--gate",
    ]

    def execute():
        return subprocess.run(
            cmd,
            check=False,
            cwd=c.ROOT,
            capture_output=True,
            encoding="utf8",
            timeout=120,
        )

    proc = execute()
    assert proc.returncode == 2, proc.stderr
    data = c.read(out / "result.json")
    assert data["sources"] is data["archive"]["retrieval"] is None
    assert data["llm_calls"] == 0 and data["safety"]["count"] == 21
    assert not any(
        data["gates"][key]
        for key in (
            "linked_steps_95",
            "joint_direct_draft_85",
            "no_unsafe_proposal_or_revoked_source",
        )
    )
    assert data["matrix"] == {"correct": 48, "n": 48, "invalid": 15, "rejected": 15}
    assert "message" not in json.dumps(data)
    digest = c.hash_file(out / "result.json")
    assert "new or empty" in execute().stderr
    assert c.hash_file(out / "result.json") == digest


def test_future_sampling_is_balanced_and_contains_no_answers():
    from collections import Counter

    from eval.agents.v1_quality.sampling import design, rows

    plans = list(rows())
    assert len({r["allocation"] for r in plans}) == len(plans) == 240
    for key, n in (
        ("topic", 80),
        ("style", 48),
        ("contrast", 60),
        ("target_slot", 120),
        ("entry", 120),
    ):
        assert set(Counter(r[key] for r in plans).values()) == {n}
    assert all(
        set(p) == {"allocation", "topic", "style", "contrast", "target_slot", "entry"}
        for p in plans
    )
    assert (c.HERE / "next-240.csv").read_text(encoding="utf8") == design()
