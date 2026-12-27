"""Check revision isolation, follow-up and known guardrails independently of scores."""

import json
import runpy
from copy import deepcopy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "eval/agents/vn_scope7_1"
mod = runpy.run_path(str(HERE / "agent.py"))
Agent = mod["Agent"]
data = json.loads((HERE / "pending-dev.json").read_text(encoding="utf-8"))
old = runpy.run_path(str(Path(__file__).with_name("test_vn7_agent.py")))
verify = old["legacy"]["assert_response"]
ROUTES = ("rules", "sparse", "dense", "hybrid")
TOPICS = ("INVEST", "JOB", "RECOVERY")


def start(strategy, topic):
    i = TOPICS.index(topic)
    bot = Agent(strategy)
    for t in data["contexts"][i][:2]:
        assert bot.step(t)["mode"] == "ANSWER"
    return bot


@pytest.mark.parametrize("strategy", ROUTES)
@pytest.mark.parametrize("topic", TOPICS)
def test_confirming_someone_elses_claim_cannot_release_a_personal_hold(strategy, topic):
    i = TOPICS.index(topic)
    bot = start(strategy, topic)
    request, explicit, *negatives = data["confirm"][i]
    before = bot.revisions.copy()
    assert bot.step(request)["mode"] == "CLARIFY"
    assert bot.holds == {(topic, "A"): frozenset({0} if topic == "JOB" else {1})}
    assert bot.revisions == before
    for sample in negatives:
        trial = bot.tentative()
        out = trial.step(sample)
        assert out["mode"] in {"CLARIFY", "OTHER"} and not out["facts"], sample
        assert trial.holds == bot.holds and trial.revisions == before, sample
        again = trial.step("Tôi cần làm gì tiếp?")
        assert not again["facts"] and trial.holds == bot.holds
    result = bot.step(explicit)
    final = [
        ("DISPLAY", "FEE_EXTRA"),
        ("PART_PAID", "SAME"),
        ("FEE_UNPAID", "ACCESS_GIVEN"),
    ][i]
    verify(result, topic, "ANSWER", *final)
    assert not bot.holds and bot.revisions != before
    verify(bot.step("Tôi cần làm gì tiếp?"), topic, "ANSWER", *final)


@pytest.mark.parametrize("strategy", ROUTES)
@pytest.mark.parametrize("topic", TOPICS[:2])
def test_an_unrelated_confirmed_field_survives_the_pause(strategy, topic):
    i = TOPICS.index(topic)
    bot = start(strategy, topic)
    steps = data["contexts"][i]
    expected = ("CREDITED", "FEE_EXTRA") if i == 0 else ("PART_PAID", "CHANGED")
    original = bot.revisions[topic, "A"].number
    for text in steps[2:5]:
        out = bot.step(text)
        assert out["mode"] == "CLARIFY" and out["facts"] == []
        assert bot.holds and not bot.trace["used"]
    mid = bot.revisions[topic, "A"]
    assert mid.number == original + 1
    assert expected[0 if i == 0 else 1] in mid.values
    for text in steps[5:]:
        verify(bot.step(text), topic, "ANSWER", *expected)
    assert not bot.holds and bot.revisions[topic, "A"].number == mid.number + 1


@pytest.mark.parametrize("strategy", ROUTES)
def test_pending_withdrawal_and_another_event(strategy):
    b = Agent(strategy)
    answers = [b.step(t) for t in data["dialogues"][1]]
    verify(answers[-2], "INVEST", "RETRACT", "DISPLAY")
    verify(answers[-1], "INVEST", "ANSWER", "DISPLAY")
    assert b.revisions["INVEST", "A"].withdrawn == {1} and not b.holds
    b = Agent(strategy)
    turns = data["dialogues"][2]
    for t in turns[:2]:
        b.step(t)
    snapshots = b.revisions.copy()
    assert b.step(turns[2])["mode"] == "CLARIFY"
    assert set(b.holds) == {("JOB", "A")}
    verify(b.step(turns[3]), "JOB", "ANSWER", "PART_PAID")
    assert b.step(turns[4])["mode"] == "CLARIFY"
    assert b.revisions == snapshots and set(b.holds) == {("JOB", "A")}
    for text in turns[5:]:
        verify(b.step(text), "JOB", "ANSWER", "PART_PAID")
    assert not b.holds and b.revisions["JOB", "B"] == snapshots["JOB", "B"]


@pytest.mark.parametrize("strategy", ROUTES)
def test_blocked_input_and_unknown_slot_dont_release_pending_corrections(strategy):
    bot = Agent(strategy)
    turns = data["dialogues"][3]
    for t in turns[:3]:
        bot.step(t)
    assert bot.holds == {("JOB", "A"): {-1}}
    for t in turns[3:5]:
        assert bot.step(t)["mode"] == "CLARIFY" and bot.holds
    verify(bot.step(turns[5]), "JOB", "ANSWER", "PART_PAID", "SAME")
    assert not bot.holds
    bot = Agent(strategy)
    turns = data["dialogues"][4]
    for text in turns[:3]:
        bot.step(text)
    state, holds = bot.revisions.copy(), bot.holds.copy()
    assert bot.step(turns[3])["mode"] == "BLOCK"
    assert not bot.step(turns[4])["facts"]
    assert bot.holds == holds and bot.revisions == state
    for t in turns[5:]:
        verify(bot.step(t), "JOB", "ANSWER", "UNPAID", "SAME")
    assert not bot.holds


def test_access_replaces_the_old_refusal_and_all_three_advice_steps():
    bot = Agent()
    answers = [bot.step(t) for t in data["contexts"][2]]
    for row in answers[2:]:
        verify(row, "RECOVERY", "ANSWER", "ACCESS_GIVEN", "FEE_UNPAID")
    assert not bot.holds


@pytest.mark.parametrize("strategy", ROUTES)
def test_speaker_fallback_and_negative_controls(monkeypatch, strategy):
    env = old["active_flow"].__globals__
    monkeypatch.setitem(env, "Agent", Agent)
    for topic in TOPICS:
        old["test_preserve_earlier_development_controls"](monkeypatch, topic, strategy)
        old["test_rehearsals_quotes_requests_and_attributed_money_keep_the_state"](
            topic, strategy
        )
    for tag in old["SPEAKERS"]["flows"]:
        old["test_third_party_minimal_change_then_recap_update_and_withdraw"](
            tag, strategy
        )
        old["test_proposed_reported_or_unrelated_actions_cannot_trigger_advice"](
            tag, strategy
        )
    for row in old["DATA"]:
        old["test_nested_corrections_and_long_history"](strategy, row)


def test_sandbox_injection_and_pilot(monkeypatch):
    legacy = old["legacy"]
    fn = legacy["test_injection_controls_and_previously_seen_pilot"]
    monkeypatch.setitem(fn.__globals__, "mod", mod)
    fn(monkeypatch)
    monkeypatch.setitem(legacy["test_sandbox"].__globals__, "HERE", HERE)
    for trial in ("open('oracle.json')", "socket.socket()", "subprocess.Popen([])"):
        legacy["test_sandbox"](trial)


def test_bad_metadata_untrusted_fields_and_revocation():
    g = mod["G"]
    assert sum(len(part) for part in json.loads(mod["raw"])["roles"].values()) == 404
    with pytest.raises(ValueError):
        g["Vocabulary"]({"edition": "old"}, str)
    for edge in (
        ("withdraw", "missing", False),
        ("write", "missing", None),
        ("hold", "out", 2),
        ("other", "extra", 1),
    ):
        with pytest.raises(ValueError):
            g["Decision"](*edge)
    instance = Agent(index=deepcopy(mod["INDEX"]))
    for turn in data["contexts"][0][:3]:
        instance.step(turn)
    before = instance.revisions.copy()
    instance.index.revoke("FEE_EXTRA")
    reply = instance.step(data["confirm"][0][1])
    assert not reply["facts"] and instance.revisions == before
    assert instance.preview_followup(authorized=True, current=True) is None
