"""Unit tests for draft VN6 revisions. The independent set is never imported here."""

import functools
import json
import operator
import runpy
import subprocess
import sys
from copy import deepcopy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "eval/agents/vn_scope6"
mod = runpy.run_path(str(HERE / "agent.py"))
Agent = mod["Agent"]
CASES = json.loads(
    (HERE.parent / "vn_scope5_1/challenge-dev.json").read_text(encoding="utf8")
)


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
        assert text.startswith(mod["OLD"]["questions"].prefixes[other])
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


CASES6 = json.loads((HERE / "edit-dev.json").read_text(encoding="utf8"))
BOUNDS = json.loads((HERE / "boundaries-dev.json").read_text(encoding="utf8"))
ROUTES = ("rules", "sparse", "dense", "hybrid")
ACTION = runpy.run_path(str(HERE.parent / "vn_scope3/actions.py"))["score"]
SCOPE = runpy.run_path(str(HERE.parent / "vn_scope4/compare.py"))
CHECK = SCOPE["obligations"]["score"]
HELP = SCOPE["helpers"]()["E"]
KB = SCOPE["load"](SCOPE["KB"] / "dialogue-kb.json")


def assert_response(response, topic, mode, *codes):
    gold = {"topic": topic, "mode": mode, "facts": sorted(codes)}
    assert not HELP["match"](gold, response, KB), (gold, response)
    assert not ACTION(gold, response)
    if mode in ("ANSWER", "RETRACT"):
        assert not CHECK(gold, response["reply"])


def ready(topic, route="hybrid", **kwargs):
    bot = Agent(route, **kwargs)
    row = CASES6[topic]
    for turn in row["start"]:
        msg = bot.step(turn)
    assert_response(msg, topic, "ANSWER", *(s[0] for s in row["slots"]))
    return bot


@pytest.mark.parametrize("topic", sorted(CASES6))
@pytest.mark.parametrize("route", ROUTES)
def test_amendments_and_retractions(topic, route):
    base = ready(topic, route)
    row = CASES6[topic]
    for action in ("drop", "edits", "denied"):
        for item in row[action]:
            bot = deepcopy(base)
            if action == "denied":
                msg = bot.step(item)
                assert msg["mode"] in ("CLARIFY", "OTHER"), item
                assert msg["facts"] == [] and not bot.trace["used"]
                assert bot.revisions == base.revisions and bot.events == base.events
                continue
            slot, text = item
            wanted = [state[0] for state in row["slots"]]
            if action == "drop":
                wanted.pop(slot)
            else:
                wanted[slot] = row["slots"][slot][1]
            response = bot.step(text)
            assert_response(
                response, topic, "RETRACT" if action == "drop" else "ANSWER", *wanted
            )
            state = bot.revisions[topic, "A"]
            assert state.number == 3
            assert state.withdrawn == ({slot} if action == "drop" else set())
            assert_response(
                bot.step("Nhắc lại giúp tôi những ý còn đúng."),
                topic,
                "ANSWER",
                *wanted,
            )
            assert bot.revisions[topic, "A"] == state


@pytest.mark.parametrize("topic", sorted(BOUNDS))
@pytest.mark.parametrize("route", ROUTES)
def test_context_boundaries(topic, route):
    base = ready(topic, route)
    lookup = dict(
        zip(
            "abcd",
            functools.reduce(operator.iadd, CASES6[topic]["slots"], []),
            strict=True,
        )
    )
    for case in BOUNDS[topic]:
        bot = deepcopy(base)
        result = bot.step(case["turn"])
        outcome = case["expect"]
        if outcome in ("?", "keep", "other", "block", "keep_answer"):
            mode = {
                "?": "CLARIFY",
                "keep": "CLARIFY",
                "other": "OTHER",
                "block": "BLOCK",
                "keep_answer": "ANSWER",
            }[outcome]
            assert result["mode"] == mode, case
            assert bot.revisions == base.revisions, case
            if mode != "ANSWER":
                assert not result["facts"]
            want = "" if outcome == "?" else "ac"
        else:
            want = outcome.lstrip("-")
            assert_response(
                result,
                topic,
                "RETRACT" if outcome.startswith("-") else "ANSWER",
                *(lookup[i] for i in want),
            )
        recap = bot.step("Vậy xin nhắc lại chuyện của tôi?")
        assert set(recap["facts"]) == {lookup[k] for k in want}, case


def test_wrong_polarity_then_explicit_withdrawal_cancel_or_correction():
    base = ready("JOB")
    assert base.step("Gỡ lời tôi nói đã gửi một nửa tiền ứng.")["mode"] == "CLARIFY"
    assert not base.step("Bây giờ tóm tắt lại nhé?")["facts"]
    yes = deepcopy(base)
    no = deepcopy(base)
    assert_response(
        yes.step("Rút lại phần về tiền ứng, giữ nguyên người nhận."),
        "JOB",
        "RETRACT",
        "SAME",
    )
    assert_response(yes.step("Tóm lại phần còn đúng?"), "JOB", "ANSWER", "SAME")
    assert no.step("Khoan đã, đừng xóa phần đó.")["mode"] == "CLARIFY"
    assert_response(no.step("Tóm tắt lại giúp tôi?"), "JOB", "ANSWER", "UNPAID", "SAME")
    assert_response(
        base.step("Xin đính chính, tôi thực ra đã nộp một phần tiền ứng."),
        "JOB",
        "ANSWER",
        "PART_PAID",
        "SAME",
    )


def test_no_reactivation_after_last_item_withdrawn():
    bot = Agent()
    assert_response(bot.step(CASES6["JOB"]["start"][0]), "JOB", "ANSWER", "UNPAID")
    assert_response(bot.step("Gỡ chi tiết về tiền ứng."), "JOB", "RETRACT")
    assert bot.step("Tôi muốn nghe lại chuyện này.")["mode"] == "CLARIFY"
    assert bot.revisions["JOB", "A"].withdrawn == {0}
    assert bot.step("Tôi chưa rõ mình đã đưa tiền ứng chưa.")["facts"] == []
    assert_response(
        bot.step("Bây giờ tôi đã ứng một nửa để nhận việc."),
        "JOB",
        "ANSWER",
        "PART_PAID",
    )
    assert bot.revisions["JOB", "A"].withdrawn == set()


def test_draft_questions_are_ephemeral_and_strictly_scoped():
    index = deepcopy(mod["INDEX"])
    opts = {"authorized": True, "current": True}
    bot = ready("RECOVERY", index=index)
    assert bot.step("Gỡ ý đã trả phí.")["mode"] == "CLARIFY"
    preview = bot.preview_edit(**opts)
    assert "phí" in preview and "điều khiển" in preview
    assert (
        bot.preview_edit()
        is bot.preview_edit(authorized=1, current=True)
        is bot.preview_edit(current=True)
        is None
    )
    assert preview.count("?") == 1 and "http" not in preview
    index.revoke("FEE_SENT")
    assert bot.preview_edit(**opts) is None
    bot = ready("INVEST")
    assert bot.step("Chưa biết họ thu phí trong lệnh hay riêng.")["mode"] == "CLARIFY"
    assert "phí" in bot.preview_edit(**opts)
    bot.step("Cô hàng xóm kể là cô đã nộp thêm phí rồi.")
    assert bot.preview_edit(**opts) is None


def test_revision_optimistic_concurrency_and_preserve():
    event = ("JOB", "A")
    schema = mod["schema"]["JOB"]
    patch = mod["Patch"]
    apply = mod["R"]["apply"]
    original = mod["Revision"](event)
    both = apply(original, patch(event, 0, write=("PART_PAID", "CHANGED")), schema)
    assert not original.slots() and both.last is None
    assert apply(both, patch(event, 1, write=("PART_PAID",)), schema) is both
    for invalid in (
        patch(event, 0, drop=0),
        patch(event, True, drop=1),
        patch(("JOB", "B"), 1, drop=1),
        patch(event, 1, write=("FEE_SENT",)),
        patch(event, 1, drop=False),
        patch(event, 1, drop=1, preserved=("UNPAID",)),
        patch(event, 1, drop=0, write=("PART_PAID",)),
        patch(event, 1),
        patch(event, 1, write=("UNPAID", "PART_PAID")),
        patch(event, 1, write=("UNPAID",), preserved=("PART_PAID",)),
    ):
        with pytest.raises(ValueError):
            apply(both, invalid, schema)
    reduced = apply(both, patch(event, 1, drop=0, preserved=("CHANGED",)), schema)
    assert (
        reduced.number == 2
        and reduced.slots() == {1: "CHANGED"}
        and reduced.withdrawn == {0}
    )
    with pytest.raises(ValueError):
        apply(reduced, patch(event, 2, drop=0), schema)
    with pytest.raises(ValueError):
        apply(
            reduced,
            patch(event, 2, write=("UNPAID",)),
            schema,
            incompatible=(("UNPAID", "CHANGED"),),
        )
    newer = apply(reduced, patch(event, 2, write=("UNPAID",)), schema)
    assert newer.number == 3 and newer.last == 0 and not newer.withdrawn
    assert both.slots() == {0: "PART_PAID", 1: "CHANGED"}


P = mod["P"]
catalog = mod["catalog"]
fake = P["Space"]("fixture", "encoder-a", "1", "queries-v2", 3)
other = P["Space"]("fixture", "encoder-b", "1", "queries-v2", 3)


def mock(role, items):
    data = {k: [2, 1, 0] if role == "documents" else [0, 1, 1] for k in items}
    return fake, P["digest"]([role, items]), data


def test_snapshot_build_roles_and_receipts():
    calls = []

    def spy(role, items):
        calls.append((role, len(items)))
        output = mock(role, items)
        items.clear()
        return output

    snapshot = P["compile_snapshot"](fake, catalog, spy)
    assert calls == [("documents", 21), ("queries", 36)]
    assert set(snapshot) == {"schema", "space", "corpus", "scores"}
    assert {v for scores in snapshot["scores"].values() for v in scores.values()} == {
        round(1 / 10**0.5, 8)
    }
    invalid = deepcopy(catalog)
    invalid["documents"]["CHANGED"] = "untrusted"
    with pytest.raises(ValueError):
        P["compile_snapshot"](fake, invalid, spy)
    assert len(calls) == 2
    for mismatch in [other, P["Space"]("fixture", "encoder-a", "1", "queries-v1", 3)]:
        with pytest.raises(ValueError):
            mod["make_index"](mismatch, snapshot, P["digest"](snapshot))
    with pytest.raises(ValueError):
        mod["make_index"](fake, snapshot, "f" * 64)
    for key in ("queries", "documents"):
        bad = deepcopy(snapshot)
        if key == "queries":
            bad["scores"].pop("Q13")
        else:
            bad["scores"]["Q13"]["CHANGED"] = 1.1
        with pytest.raises(ValueError):
            mod["make_index"](fake, bad, P["digest"](bad))


@pytest.mark.parametrize(
    "problem", ["identity", "missing", "receipt", "zero", "size", "nonfinite", "type"]
)
@pytest.mark.parametrize("target", ["documents", "queries"])
def test_no_mix_or_incomplete_vectors(problem, target):
    def invalid(role, items):
        model, proof, rows = mock(role, items)
        if role == target:
            key = next(iter(rows))
            if problem == "identity":
                model = other
            elif problem == "missing":
                del rows[key]
            elif problem == "receipt":
                proof = "x"
            else:
                rows[key] = {
                    "zero": [0] * 3,
                    "size": [1, 2],
                    "nonfinite": [0, 1, float("nan")],
                    "type": [1, True, 1],
                }[problem]
        return model, proof, rows

    with pytest.raises(ValueError):
        P["compile_snapshot"](fake, catalog, invalid)


def test_real_offline_gemini_and_local_adapter_are_isolated():
    demo = runpy.run_path(str(HERE / "provider_demo.py"))
    google = demo["select"]("google")
    local = demo["select"]("local")
    query = "vừa chuyển một nửa tiền cọc"
    left = google.rank(query)
    right = local.rank(query)
    assert left.sparse == right.sparse and left.dense != right.dense
    assert left.epoch != right.epoch and left.profiles == right.profiles
    opts = {"current": True, "authorized": True}
    assert "PART_PAID" in google.hints(left, "JOB", **opts)
    assert not local.hints(left, "JOB", **opts)
    assert not google.hints(right, "JOB", **opts)
    old = ready("JOB", index=google)
    new = ready("JOB", index=local)
    assert old.step(query) == new.step(query)
    local.revoke("PART_PAID")
    assert not local.hints(right, "JOB", **opts)
    assert "PART_PAID" in google.hints(left, "JOB", **opts)
    with pytest.raises(ValueError):
        demo["select"]("not-approved")
    with pytest.raises(ValueError):
        P["Space"]("https://service", "m", "1", "t", 3)
