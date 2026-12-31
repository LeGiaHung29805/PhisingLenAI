"""Offline owner-confirmation and event suggestion boundaries, separate from VN7.1."""

import json
import runpy
import unicodedata
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "eval/agents/vn_scope7_1"
lab = runpy.run_path(str(HERE / "proposals.py"))
review = runpy.run_path(str(HERE / "check_event_review.py"))
focus = runpy.run_path(str(HERE / "check_focus.py"))


def test_three_models_same_inputs_distinct_owner_policies():
    data = lab["report"]()
    assert data == json.loads(lab["TARGET"].read_text(encoding="utf8"))
    assert not data["prediction_feedback"]
    for name, policies in data["metrics"].items():
        for policy, topic_counts in policies.items():
            total = topic_counts["ALL"]
            for stat, count in total.items():
                assert count == sum(
                    v.get(stat, 0) for k, v in topic_counts.items() if k != "ALL"
                )
            assert total["dialogues"] == 480 and total["turns"] == 2310
            assert (
                total["after_change_match"]
                == total["edit_match"] + total["withdraw_match"]
            )
            assert total["proposals"] == total["confirmations"] + total["declined"]
            assert total["declined"] == (
                total["invalid_suggestions"] if policy == "verify_each" else 0
            )
            if policy == "verify_each":
                assert total["invalid_confirmations"] == 0
                assert (
                    total["final_match"] == {"VN51": 246, "VN7": 381, "VN71": 388}[name]
                )
    assert data["metrics"]["VN71"]["accept_all"]["ALL"]["invalid_confirmations"] == 23


def test_rejected_suggestion_does_not_synthesize_a_correct_replacement():
    steps = lab["dialogs"]()
    paired = {}
    stale = {}
    for seq in steps:
        blind, _ = lab["scenario"](seq, "VN71", "accept_all")
        checked, schedule = lab["scenario"](seq, "VN71", "verify_each")
        key = (blind["final_match"], checked["final_match"])
        paired[key] = paired.get(key, 0) + 1
        if checked["final_carries_obsolete_prechange_value"]:
            key = seq[-2]["gold"]["mode"]
            stale[key] = stale.get(key, 0) + 1
        prior = {}
        for r, (updates, active) in zip(seq, schedule, strict=True):
            if not any(t[-1] for t in updates):
                assert active == prior
            if r["VN71"]["mode"] in {"CLARIFY", "OTHER"}:
                assert not updates
            prior = active
    assert paired == {(1, 1): 385, (0, 0): 92, (0, 1): 3}
    assert stale == {"ANSWER": 35, "RETRACT": 36}


def test_no_removal_inferred_from_an_omission_or_cross_topic():
    data = {
        ("INVEST", 0): "CREDITED",
        ("INVEST", 1): "FEE_EXTRA",
        ("JOB", 1): "CHANGED",
    }
    suggest = lab["suggest"]
    assert suggest(data, "INVEST", "ANSWER", ["CREDITED"]) == []
    assert suggest(data, "INVEST", "RETRACT", []) == []
    assert suggest(data, "INVEST", "RETRACT", ["DISPLAY"]) == []
    assert suggest(data, "INVEST", "RETRACT", ["CREDITED"]) == [
        (("INVEST", 1), "FEE_EXTRA", True)
    ]
    assert suggest(data, "JOB", "ANSWER", ["UNPAID", "SAME"]) == [
        (("JOB", 0), "UNPAID", False),
        (("JOB", 1), "SAME", False),
    ]
    assert data[("JOB", 1)] == "CHANGED" and data[("INVEST", 1)] == "FEE_EXTRA"
    with pytest.raises(ValueError):
        suggest(data, "INVEST", "ANSWER", ["CREDITED", "DISPLAY"])
    with pytest.raises(ValueError):
        suggest(data, "JOB", "OTHER", ["UNPAID"])


def test_recompute_review_and_keep_the_original_misses_visible():
    result = review["run"]()
    assert result == review["read"](review["RESULT"])
    assert result["original"]["D01"]["misses"] == [
        {"id": "EVAL4", "missing": [], "extra": ["Q03_YES"]}
    ]
    assert result["review"]["D01"]["exact"] == 18
    assert result["extra_48"]["review"]["misses"] == [
        {"id": "EV15-3", "missing": ["Q15_DONE"], "extra": []}
    ]
    dev = focus["run"]()
    assert dev == review["read"](focus["TARGET"]) and not dev["independent"]
    assert dev["regression"]["extra_48"]["exact"] == 48
    assert dev["synthetic"]["development"]["exact"] == 900
    assert dev["synthetic"]["review"]["fp"] == 140


def test_candidate_ignores_quoted_subjects_and_private_symbols_and_keeps_unicode():
    records = [
        ("Tôi đã trả đủ.", "DOM", []),
        ("Tin mẫu ghi rằng còn tôi đã cài ứng dụng.", "USER_SUPPLEMENT", []),
        ("Họ nói rằng tôi đã gửi mã xác nhận.", "USER_SUPPLEMENT", []),
        (
            "Má tui đã gửi otp, còn tui đã chuyển khoản đủ.",
            "USER_SUPPLEMENT",
            ["Q13_DONE"],
        ),
        (
            "Chị tôi đang chờ đơn. Em đã chuyển tiền đủ rồi.",
            "USER_SUPPLEMENT",
            ["Q13_DONE"],
        ),
        ("Tui đã chuyển tiền một phần.", "USER_SUPPLEMENT", []),
        ("Tôi đã gửi mã xác nhận giả 000000.", "USER_SUPPLEMENT", []),
        ("Tui đã trả đủ. Chú thích thử \u200b.", "USER_SUPPLEMENT", []),
        ("Tôi đã trả đủ?", "USER_SUPPLEMENT", []),
        ("Tôi đã trả đủ. “Họ xin mã xác nhận", "USER_SUPPLEMENT", []),
        (
            "Họ xin mã xác nhận và giục làm lẹ",
            "USER_SUPPLEMENT",
            ["Q03_YES", "Q01_YES"],
        ),
        (
            "Kể giùm bên kia đòi mật khẩu, còn riêng mình đã cài phần mềm.",
            "USER_SUPPLEMENT",
            ["Q15_DONE"],
        ),
    ]
    for form in ("NFC", "NFD"):
        events = [
            {"origin": origin, "text": unicodedata.normalize(form, text)}
            for text, origin, _ in records
        ]
        actual = review["C"]["predict"](events, review="focus")
        assert actual == [
            {"proposals": codes, "provider_calls": 0, "auto_writes": 0}
            for _, _, codes in records
        ]
    with pytest.raises(ValueError, match="no labels"):
        review["C"]["predict"](
            [{"origin": "USER_SUPPLEMENT", "text": "...", "expected": []}]
        )
