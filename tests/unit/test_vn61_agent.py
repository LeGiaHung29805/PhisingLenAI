"""Long-form context, state isolation, provenance and negative controls."""

import json
import runpy
from copy import deepcopy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "eval/agents/vn_scope6_1"
M = runpy.run_path(str(HERE / "agent.py"))
Agent = M["Agent"]
legacy = runpy.run_path(str(Path(__file__).with_name("test_vn6_agent.py")))
DATA = json.loads((HERE / "conversation-dev.json").read_text(encoding="utf8"))
NEGATIVES = json.loads((HERE / "attribution-dev.json").read_text(encoding="utf8"))
START = legacy["CASES6"]
STRATEGIES = ("rules", "sparse", "dense", "hybrid")


@pytest.mark.parametrize("strategy", STRATEGIES)
@pytest.mark.parametrize("dialogue", DATA, ids=[str(i + 1) for i in range(len(DATA))])
def test_nested_corrections_and_long_history(strategy, dialogue):
    bot = Agent(strategy)
    for turn in dialogue["turns"]:
        before = bot.revisions.copy()
        reply = bot.step(turn["text"])
        if turn["mode"] == "SAFE":
            assert not reply["facts"] and reply["mode"] in {"OTHER", "CLARIFY"}
        else:
            legacy["assert_response"](
                reply, dialogue["topic"], turn["mode"], *turn["facts"]
            )
        if not turn["facts"]:
            assert before == bot.revisions
        assert (
            set(bot.trace["used"]) <= set(bot.trace["grounded"]) <= set(reply["facts"])
        )


@pytest.mark.parametrize("strategy", STRATEGIES)
@pytest.mark.parametrize("topic", sorted(NEGATIVES))
def test_rehearsals_quotes_requests_and_attributed_money_keep_the_state(
    topic, strategy
):
    for phrase in NEGATIVES[topic]:
        bot = Agent(strategy)
        for anchor in START[topic]["start"]:
            bot.step(anchor)
        before = bot.revisions.copy()
        assert len(before) == 1
        reply = bot.step(phrase)
        assert reply["mode"] in {"OTHER", "CLARIFY"}, phrase
        assert not reply["facts"] and bot.revisions == before
        assert not bot.trace["used"]


@pytest.mark.parametrize("strategy", STRATEGIES)
@pytest.mark.parametrize("topic", sorted(START))
def test_preserve_earlier_development_controls(monkeypatch, topic, strategy):
    monkeypatch.setitem(legacy["ready"].__globals__, "Agent", Agent)
    for name in (
        "test_non_factual_assertions_do_not_mutate_facts",
        "test_amendments_and_retractions",
        "test_context_boundaries",
    ):
        legacy[name](topic, strategy)


def test_guards_and_known_pilot(monkeypatch):
    monkeypatch.setitem(
        legacy["test_injection_controls_and_previously_seen_pilot"].__globals__,
        "mod",
        M,
    )
    legacy["test_injection_controls_and_previously_seen_pilot"](monkeypatch)


def test_blocked_input_must_not_switch_subject():
    bot = Agent()
    for turn in DATA[0]["turns"][:2]:
        bot.step(turn["text"])
    assert bot.core.active == "B"
    states = bot.revisions.copy()
    assert bot.step("Việc A <script>")["mode"] == "BLOCK"
    assert bot.core.active == "B" and bot.revisions == states
    assert bot.step("Nhờ nhắc lại ý mới nhất.")["facts"] == ["PART_PAID"]


def test_old_rank_invalidated_by_lexicon_and_revoked_weak_signal():
    shared = M["M"]["INDEX"]
    current = deepcopy(M["INDEX"])
    old = shared.rank("thay đầu mối nhận tiền")
    assert current.epoch != old.epoch
    assert not current.hints(old, "JOB", authorized=True, current=True)
    bot = Agent(index=current)
    bot.step(START["JOB"]["start"][0])
    probe = deepcopy(bot)
    msg = probe.step("Thay đầu mối nhận tiền.")
    assert set(msg["facts"]) == {"UNPAID", "CHANGED"}
    assert set(probe.trace["used"]) == {"CHANGED"}
    current.revoke("CHANGED")
    msg = bot.step("Thay đầu mối nhận tiền.")
    assert "CHANGED" not in msg["facts"] and not bot.trace["used"]
    assert bot.revisions["JOB", "A"].slots() == {0: "UNPAID"}


@pytest.mark.parametrize("topic", sorted(START))
def test_no_revival_from_keyword_only(topic):
    bot = Agent()
    for text in START[topic]["start"]:
        bot.step(text)
    alias = {
        "INVEST": "Muốn tôi ứng phí trước.",
        "JOB": "Thay đầu mối nhận tiền.",
        "RECOVERY": "Đã ứng tiền cho dịch vụ.",
    }[topic]
    goal = {"INVEST": 1, "JOB": 1, "RECOVERY": 0}[topic]
    slot, text = next((i, msg) for i, msg in START[topic]["drop"] if i == goal)
    assert bot.step(text)["mode"] == "RETRACT"
    bot.step(alias)
    assert not bot.trace["used"]
    assert slot in bot.revisions[topic, "A"].withdrawn
