"""Test the evaluation contract without needing Node, a provider, a user or a database."""

import json
from copy import deepcopy

import pytest

from eval.agents.mira_hax import loop, probe, selector, state
from eval.agents.mira_hax.__main__ import offline, queue

HERE = loop.HERE


def inputs():
    return [
        loop.read(HERE / (f + ".json"))
        for f in ("cases", "oracle", "questions", "targets")
    ]


def test_inputs_and_copy():
    cases, gold, bank, targets = inputs()
    loop.validate(cases, gold, bank, targets)
    assert loop.locked() == loop.read(HERE / "lock.json")
    assert sum(len(q["options"]) for q in bank["questions"]) == 61
    assert sum(len(y) for k, y in gold.items() if k.startswith("P")) == 67
    assert len({r["topic"] for r in bank["questions"]}) == 6


@pytest.mark.parametrize(
    "problem", ["missing", "changed", "duplicate", "untrusted", "leaked"]
)
def test_reject_bad_benchmark(problem):
    cases, gold, bank, targets = inputs()
    if problem == "missing":
        gold.pop("P01")
    elif problem == "changed":
        bank["questions"][0]["options"].reverse()
    elif problem == "duplicate":
        first, second = bank["questions"][0]["options"][:2]
        first["label"] = second["label"]
    elif problem == "untrusted":
        bank["scope"] = "PUBLISHED"
    elif problem == "leaked":
        cases["T01"]["expected"] = "JOB"
    with pytest.raises(ValueError):
        loop.validate(cases, gold, bank, targets)


@pytest.mark.parametrize("policy", ["first", "kb"])
def test_all_scripted_checkpoints(policy):
    cases, gold, bank, targets = inputs()
    rows = {k: r for k, r in cases.items() if r["lane"] in {"path", "guard"}}
    out = {}
    for k, r in rows.items():
        series = state.states(r, bank)
        before = deepcopy((series, bank))
        out[k] = [selector.choose(s, bank, policy) for s in series]
        assert before == (series, bank)
    actual = loop.score(rows, gold, targets, out)
    if policy == "kb":
        assert all(r["ok"] for r in actual.values())
    else:
        assert not actual["B16"]["ok"] and not actual["P05"]["ok"]


def test_loss_of_one_card_preserves_other_choices():
    _, _, bank, _ = inputs()
    s = state.start("JOB", bank)
    # Same mechanism as B13, applied to a different domain with no row ID.
    s["topic"] = "GOV"
    s["available"] = {"INDEPENDENT_CHECK"}
    question = selector.choose(s, bank, "kb")
    assert question["target"] == "verification"
    actual = [selector.project(s, o) for o in question["options"]]
    assert actual == [None, "INDEPENDENT_CHECK", None, None, None]
    s["publish"] = "REVOKED"
    assert selector.choose(s, bank, "kb") is None
    s["publish"] = "PUBLISHED"
    s["overrides"] = {"INDEPENDENT_CHECK": "BAD"}
    assert selector.choose(s, bank, "kb") is None


def test_pending_has_priority_and_cannot_reopen_a_removed_fact():
    _, _, bank, _ = inputs()
    s = state.start("JOB", bank)
    s["pending"] = "J2"
    assert selector.choose(s, bank, "kb")["id"] == "J2"
    s = state.apply(s, "beneficiary=SAME", bank)
    s = state.apply(s, "!beneficiary", bank)
    assert selector.choose(s, bank, "kb")["id"] == "J1"
    s["budget"] = 0
    assert selector.choose(s, bank, "kb") is None


def test_non_answers_never_turn_into_negative_assertions():
    _, _, bank, _ = inputs()
    s = state.start("INVEST", bank)
    pending = state.apply(s, "?fee=FEE_EXTRA", bank)
    assert pending["known"] == {} and pending["revision"] == 0
    assert state.apply(pending, "cancel", bank) == s
    s = state.apply(s, "fee=UNSURE", bank)
    assert s["known"] == {} and s["blocked"] == {"fee"}
    assert selector.choose(s, bank, "kb")["target"] == "receipt"


def test_projection_stops_when_there_is_no_change_in_advice():
    _, _, bank, _ = inputs()
    s = state.start("DELIVERY", bank)
    s["overrides"] = dict.fromkeys(s["available"], "GENERAL")
    assert selector.choose(s, bank, "kb") is None


def test_ui_tiers_and_privacy():
    public = "<p>Rủi ro cao. Không mở liên kết.</p>"
    markup = public + "<details><summary>Hỗ trợ</summary>Mã truy vết</details>"
    result = loop.surface({"lane": "view", "view": "result"}, probe.render(markup))
    assert result == {"plain": True, "private": False, "useful": True}
    assert loop.surface({"lane": "view", "view": "result"}, probe.render(public))[
        "private"
    ]
    assert not loop.plain("B1 / E01")
    assert not loop.plain("CARD:synthetic-01:x")
    assert not loop.plain("")


def test_saved_results_and_queue_are_reproducible():
    path = HERE / "results"
    a, old, patch, b = [
        loop.read(path / (k + ".json"))
        for k in ("first", "initial", "correction", "kb")
    ]
    for d in (a, old, patch, b):
        assert d["benchmark"] == loop.digest(HERE / "lock.json")
        assert loop.summarize(d["records"]) == d["metrics"]
        assert set(d["records"]) == set(inputs()[0])
    assert loop.compare(old, patch) == patch["comparison"]
    assert patch["comparison"]["fixed"] == ["B13"]
    assert patch["records"] == b["records"]
    assert loop.compare(a, b) == b["comparison"]
    assert queue(b) == (path / "queue.csv").read_text(encoding="utf8")
    for r in inputs()[0].values():
        if "message" in r:
            assert r["message"] not in json.dumps(b, ensure_ascii=False)
    assert len(b["guided_v1"]) == 12
    assert all(len(row["options"]) == 2 for row in b["guided_v1"])


def test_refuse_incompatible_comparison():
    base = loop.read(HERE / "results/kb.json")
    clone = deepcopy(base)
    assert not loop.compare(base, clone)["new_failures"]
    clone["benchmark"] = "wrong"
    with pytest.raises(ValueError, match="Different"):
        loop.compare(base, clone)
    clone = deepcopy(base)
    clone["records"]["T03"]["failed"].append("NEW")
    assert loop.compare(base, clone)["new_failures"] == [["T03", "NEW"]]


def test_local_only():
    with pytest.raises(RuntimeError):
        offline("socket.connect", ())


def test_cycle_distinguishes_arms_from_same_arm_over_time():
    from eval.agents.mira_hax.cycle import review

    a = loop.read(HERE / "results/first.json")
    b = loop.read(HERE / "results/kb.json")
    report = review(a, b, b)
    assert len(report["selector_comparison"]["fixed"]) == 11
    assert report["regression_free"] and not report["quality_pass"]
    assert report["since_previous"]["fixed"] == []
    assert sum(len(v["failures"]) for v in report["metrics"].values()) == 17
    with pytest.raises(ValueError, match="kb baseline"):
        review(a, b, a)
    with pytest.raises(ValueError, match="Candidate"):
        review({**a, "candidate": "changed"}, b, b)
    prior = deepcopy(b)
    prior["records"]["T03"].update(ok=True, failed=[])
    prior["metrics"] = loop.summarize(prior["records"])
    report = review(a, b, prior)
    assert not report["regression_free"]
    assert report["since_previous"]["regressed"] == ["T03"]


def test_handover_examples_match_the_bank_and_cover_hax():
    import re

    root = probe.ROOT / "docs/specs/006-mira-kb-hax"
    spec = (root / "06-contract/spec.md").read_text(encoding="utf8")
    hax = (root / "07-hax/spec.md").read_text(encoding="utf8")
    payload, answer = [
        json.loads(raw) for raw in re.findall(r"```json\n(.*?)\n```", spec, re.DOTALL)
    ]
    plan = payload["question_plan"]
    bank = inputs()[2]["questions"]
    question = next(q for q in bank if q["id"] == plan["question_id"])
    assert all(question[k] == plan[k] for k in ("prompt", "why", "help"))
    assert plan["options"] == [
        {"code": o["code"], "label": o["label"]} for o in question["options"]
    ]
    assert answer["issue_id"] == plan["issue_id"]
    assert answer["session_version"] == payload["session_version"]
    assert answer["option_code"] in {o["code"] for o in plan["options"]}
    matrix = hax.split("### 7.3.", 1)[1].split("### 7.4.", 1)[0]
    assert re.findall(r"^\| G(\d+) · ", matrix, re.MULTILINE) == [
        str(i) for i in range(1, 19)
    ]


def test_issued_question_cannot_bypass_expiry_scope_or_emergency():
    _, _, bank, _ = inputs()
    s = state.start("INVEST", bank)
    s.update(pending="I1", budget=0)
    assert selector.choose(s, bank, "kb")["id"] == "I1"
    for change in (
        {"rights": False},
        {"object": "B"},
        {"urgent": True},
        {"current": False},
        {"fresh": False},
        {"active": False},
        {"publish": "REVOKED"},
        {"release": "other"},
    ):
        assert selector.choose({**s, **change}, bank, "kb") is None
