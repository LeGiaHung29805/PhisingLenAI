"""Check the user-selected fallback stays separate from autonomous benchmark results."""

import json
import runpy
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "eval/agents/vn_scope7_1"
manual = runpy.run_path(str(HERE / "manual_repair.py"))
questions = runpy.run_path(str(HERE / "question_checks.py"))
ALLOW = {
    "revision": 8,
    "seen": 8,
    "authorized": True,
    "current": True,
    "confirmed": True,
}
STATE = {("INVEST", 0): "DISPLAY", ("INVEST", 1): "FEE_EXTRA"}


def test_all_bank_options_and_suppression():
    board = questions["verify"]()
    assert board == questions["read"](questions["TARGET"])
    totals = [board["banks"][name] for name in questions["EDITION"]]
    assert [row["mappings"] for row in totals] == [168, 360, 384]
    assert [row["no_write"] for row in totals] == [36, 84, 84]
    assert [row["suppressed"] for row in totals] == [72, 168, 168]
    assert (
        board["paired_template_ids"] == 66
        and board["semantic_equivalence"] == "NOT_REVIEWED"
    )


def test_database_mapping_distinguishes_missing_from_unknown_and_pins_edition():
    select = questions["select_option"]
    first, second, last = map(questions["build"], questions["EDITION"])
    assert select(first, "Q03", "A", "Q03_SKIP") is None
    assert select(first, "Q03", "A", "Q03_UNKNOWN") == {
        "kind": "FACT",
        "key": "CTX_R03",
        "value": "UNKNOWN",
    }
    assert select(last, "Q36", "B", "Q36_DEDUCT") == {
        "kind": "CONTEXT",
        "key": "UNLOCK_FEE",
        "value": "DEDUCT",
    }
    for bank, code in (
        (second, "Q36_DEDUCT"),
        (last, "Q35_CREDITED"),
        (last, "Q36_FAKE"),
    ):
        with pytest.raises(ValueError):
            select(bank, "Q36", "B", code)
    with pytest.raises(ValueError):
        select(first, "Q01", "C", "Q01_YES")
    with pytest.raises(ValueError):
        questions["build"]("LIVE")


def test_mismatched_database_field_is_detected(monkeypatch):
    verify = questions["verify"]

    def corrupt(edition):
        bank = questions["build"](edition)
        bank["Q03"]["options"][0]["write"]["kind"] = "CONTEXT"
        return bank

    monkeypatch.setitem(verify.__globals__, "build", corrupt)
    with pytest.raises(ValueError, match="mapping"):
        verify()


def test_exercise_scores_actual_readback_against_same_rubric():
    lab = manual["report"]()
    assert lab == json.loads(manual["TARGET"].read_text(encoding="utf8"))
    assert not lab["nlp_score"] and not lab["published"]
    total = lab["results"]["ALL"]
    assert total["initial_state_matches"] == 388
    assert total["recovered"] == 63 and total["lost"] == 0
    assert total["final_state_matches"] == total["final_reply_matches"] == 451
    assert total["REPLACE"] == 35 and total["RETRACT"] == 36 and total["SET"] == 7
    assert len(lab["remaining"]) == 29 and total["empty_state"] == 14
    assert all(len(r["missing"]) == 1 for r in lab["remaining"])


def test_one_field_at_a_time_no_invention_in_other_slot():
    preview = manual["preview"]
    assert preview(STATE, ("INVEST", 1, None), **ALLOW) == (
        "RETRACT",
        {
            "topic": "INVEST",
            "code": "FEE_EXTRA",
            "object_key": "A",
            "revision": 8,
            "retract": True,
        },
    )
    assert preview(STATE, ("INVEST", 1, "FEE_EXTRA"), **ALLOW) == ("UNCHANGED", None)
    assert preview({}, ("INVEST", 0, None), **ALLOW) == ("UNCHANGED", None)
    assert preview({}, ("INVEST", 0, "CREDITED"), **ALLOW)[0] == "SET"
    assert preview(STATE, ("INVEST", 0, "CREDITED"), **ALLOW)[0] == "REPLACE"
    assert STATE == {("INVEST", 0): "DISPLAY", ("INVEST", 1): "FEE_EXTRA"}
    current = {"current": True, "authorized": True, "pending": False}
    result = manual["render"]("INVEST", {("INVEST", 1): "FEE_EXTRA"}, **current)
    assert result["facts"] == ["FEE_EXTRA"]
    empty = manual["render"]("INVEST", {}, **current)
    assert empty["mode"] == "CLARIFY" and not empty["facts"]
    for k, value in (("current", False), ("pending", True), ("authorized", 1)):
        assert manual["render"]("INVEST", STATE, **{**current, k: value}) is None


@pytest.mark.parametrize(
    "field,value",
    [
        ("revision", 7),
        ("revision", True),
        ("seen", 0),
        ("seen", True),
        ("confirmed", False),
        ("authorized", 1),
        ("current", None),
    ],
)
def test_no_stale_or_unconfirmed_manual_mutations(field, value):
    with pytest.raises(ValueError):
        manual["preview"](STATE, ("INVEST", 0, None), **{**ALLOW, field: value})


@pytest.mark.parametrize(
    "invalid",
    [
        ("JOB", 0, "PART_PAID"),
        ("INVEST", 1, "CREDITED"),
        ("INVEST", 1, "UNKNOWN"),
        ("INVEST", 1, "SHARED"),
        ("INVEST", True, None),
    ],
)
def test_editor_declines_other_topics_fields_and_unmapped_values(invalid):
    with pytest.raises(ValueError):
        manual["preview"](STATE, invalid, **ALLOW)
