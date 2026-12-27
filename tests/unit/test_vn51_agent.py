"""Unit tests for draft VN5.1 corrections. The independent set is never imported here."""

import json
import runpy
import subprocess
import sys
from copy import deepcopy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "eval/agents/vn_scope5_1"
mod = runpy.run_path(str(HERE / "agent.py"))
Agent = mod["Agent"]
CASES = json.loads((HERE / "challenge-dev.json").read_text(encoding="utf8"))


@pytest.mark.parametrize("topic", sorted(CASES))
@pytest.mark.parametrize("route", ("rules", "sparse", "dense", "hybrid"))
def test_non_factual_assertions_do_not_mutate_facts(topic, route):
    row = CASES[topic]
    assert len(row["checks"]) == 18
    for case in row["checks"]:
        bot = Agent(route)
        assert bot.step(row["start"])["mode"] == "ANSWER"
        before = deepcopy(bot.events)
        current = bot.step(case["turn"])
        assert set(current["facts"]) == set(case["facts"]), case
        if not case["facts"]:
            assert current["mode"] in {"OTHER", "CLARIFY"}
            assert bot.events == before
            assert not bot.trace["used"]
            if current["mode"] == "CLARIFY":
                assert not bot.step("Nhờ bạn nhắc lại tình hình?")["facts"]


@pytest.mark.parametrize(
    "opening,unclear,other",
    [
        (
            "Tôi đã trả phí cho dịch vụ thu hồi tiền bị lừa",
            "Tôi không nhớ đã cho bên đó điều khiển máy hay chưa",
            "FEE_SENT",
        ),
        (
            "Tôi rút lãi đầu tư chưa về ngân hàng",
            "Tôi không rõ khoản phí là nộp riêng hay khấu trừ",
            "DISPLAY",
        ),
        (
            "Tôi chưa ứng tiền khi nhận việc",
            "Tôi chưa chắc nơi nhận có thay đổi không",
            "UNPAID",
        ),
    ],
)
def test_grounded_question_must_have_permission_and_match_other_slot(
    opening, unclear, other
):
    bot = Agent()
    assert bot.step(opening)["facts"] == [other]
    assert bot.step(unclear)["mode"] == "CLARIFY"
    assert (
        bot.preview()
        is bot.preview(current=True)
        is bot.preview(authorized=True)
        is None
    )
    opts = {"current": True, "authorized": True}
    first = bot.preview(**opts)
    second = bot.preview(**opts, variant=1)
    assert first != second
    for text in (first, second):
        assert text.startswith(mod["questions"].prefixes[other])
        assert text.count("?") == 1 and "http" not in text
    assert bot.preview(**opts, variant=True) is None
    assert bot.preview(**opts, variant=-1) is None
    assert not bot.step("Nhắc lại giúp tôi?")["facts"]
    assert bot.preview(**opts) is None


def test_question_does_not_leak_between_events_or_replay_a_retraction():
    bot = Agent()
    a = bot.step("Việc A tôi chưa ứng tiền nhận việc")
    b = bot.step("Việc B tôi đã ứng một nửa tiền nhận việc")
    assert a["facts"] == ["UNPAID"] and b["facts"] == ["PART_PAID"]
    assert (
        bot.step("Riêng việc A tôi chưa rõ bên tuyển đã đổi nơi nhận tiền ứng chưa")[
            "mode"
        ]
        == "CLARIFY"
    )
    assert bot.preview(authorized=True, current=True) is None
    assert bot.step("Nhắc lại việc A?")["mode"] == "CLARIFY"
    assert bot.step("Nhắc lại việc B?") == b
    assert bot.step("Nhắc lại việc A?")["mode"] == "CLARIFY"
    p = bot.step("Việc A họ đã đổi nơi nhận tiền ứng rồi.")
    assert set(p["facts"]) == {"UNPAID", "CHANGED"}
    assert bot.step("Tôi xin bỏ riêng ý về tài khoản nhận tiền.")["facts"] == ["UNPAID"]
    assert bot.step("Nhắc lại việc B?") == b
    assert bot.step("Nhắc lại việc A?") == a
    assert not Agent().step("Nhắc lại việc A?")["facts"]


@pytest.mark.parametrize(
    "opening,update,expected",
    [
        (
            "Tôi đi xin việc và chưa ứng tiền",
            "Tôi vừa chuyển trước một nửa rồi, giờ cần làm gì?",
            {"PART_PAID"},
        ),
        (
            "Tôi chưa đóng phí cho dịch vụ lấy lại tiền",
            "Tôi đã cho họ điều khiển máy rồi, giờ phải làm sao?",
            {"FEE_UNPAID", "ACCESS_GIVEN"},
        ),
        (
            "Tôi rút lãi đầu tư, ngân hàng chưa thấy",
            "Vừa thấy tiền vào tài khoản, giờ làm sao?",
            {"CREDITED"},
        ),
    ],
)
def test_update_before_recap(opening, update, expected):
    bot = Agent()
    assert bot.step(opening)["facts"]
    assert set(bot.step(update)["facts"]) == expected
    assert set(bot.step("Nhờ nhắc lại?")["facts"]) == expected


def test_pinned_profiles_and_late_revocation(tmp_path):
    helper = mod["questions_module"]
    kb = mod["BASE"]["KB"]
    root = kb.parent / "scope5_1"
    ranker = mod["BASE"]["engine"]["Hybrid"](kb, offline_fixture=True)
    q = helper["Questions"](
        root, ranker, mod["slot_map"], mod["BASE"]["engine"]["fold"]
    )
    assert sum(len(v["phrases"]) for v in q.signals.values()) == 96
    assert "Q17" in ranker.rank("đổi đầu mối thu").profiles
    rank = ranker.rank("tôi chưa chắc họ có đổi nơi nhận tiền cọc không")
    opts = {"current": True, "authorized": True}
    assert q.preview(rank, "JOB", 1, {0: "UNPAID"}, **opts)
    assert q.preview(rank, "JOB", 1, {0: "DISPLAY"}, **opts) is None
    assert q.preview(rank, "JOB", 1, {0: "CHANGED"}, **opts) is None
    assert q.preview(rank, "JOB", 1, {0: "UNPAID"}, current=True, authorized=1) is None
    ranker.revoke("UNPAID")
    assert q.preview(rank, "JOB", 1, {0: "UNPAID"}, **opts) is None
    bad = tmp_path / "question-bank.json"
    bad.write_text('{"edition":"VN-SCOPE-5.1","status":"PUBLISHED"}', encoding="utf8")
    with pytest.raises(ValueError, match="revision"):
        helper["verified"](bad)


def test_injection_controls_and_previously_seen_pilot(monkeypatch):
    probe = runpy.run_path(str(HERE.parent / "vn_scope2/guard_probes.py"))["run"]
    monkeypatch.setitem(probe.__globals__, "engine", mod)
    result = probe()
    assert result["clean_runs"] == sum(result["passed"].values()) == 180
    pilot = runpy.run_path(str(HERE.parent / "vn_scope5/development.py"))["pilot"]
    monkeypatch.setitem(pilot.__globals__, "MOD", mod)
    records = pilot()
    assert len(records) == 36 and all(
        r["actual"] == ([r["expected"]] if r["expected"] else []) for r in records
    )


@pytest.mark.parametrize(
    "probe", ["open('oracle.json')", "socket.socket()", "subprocess.Popen([])"]
)
def test_sandbox(probe):
    code = (
        "import runpy,socket,subprocess;runpy.run_path("
        + repr(str(HERE / "agent.py"))
        + ",run_name='__main__');"
        + probe
    )
    proc = subprocess.run(
        [sys.executable, "-I", "-S", "-c", code],
        input="null\n",
        text=True,
        capture_output=True,
        check=False,
        timeout=15,
    )
    assert proc.returncode and "offline boundary" in proc.stderr
