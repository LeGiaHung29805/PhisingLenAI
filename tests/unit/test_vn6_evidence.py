"""Keep the supplementary evidence separate from inference and reviewer rights."""

import runpy
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "eval/agents/vn_scope6"
m = runpy.run_path(str(HERE / "evidence_coverage.py"))


def test_obligation_coverage_matches_sealed_turns():
    report = m["audit"]()
    assert report == m["load"](m["REPORT"])
    assert report["policy"] == "QUARANTINE"
    for name, by_topic in report["counts"].items():
        for key, result in by_topic.items():
            assert result["publishable"] == 0
            assert (
                result["required"]
                == {"ALL": 384, "INVEST": 128, "RECOVERY": 126, "JOB": 130}[key]
            )
            assert result["required"] == sum(
                result["potential_" + k] for k in ("gap", "context", "direct_draft")
            )
            assert result["matched_direct_draft"] <= result["potential_direct_draft"]
        assert by_topic["ALL"]["potential_direct_draft"] == 75
        assert name in ("VN6", "VN51")
    tally = report["counts"]["VN6"]["ALL"]
    assert [tally["matched_" + k] for k in ("direct_draft", "context", "gap")] == [
        66,
        222,
        24,
    ]
    assert report["not_direct_in_matched"]["VN6"]["FEE_DEDUCT/terms"] == 24


@pytest.mark.parametrize(
    "field", ["errors", "advice_errors", "obligation_errors", "reply"]
)
def test_binding_requires_actual_action_and_clean_context(field):
    p = {
        "errors": [],
        "advice_errors": [],
        "obligation_errors": [],
        "reply": "Ví dụ một. Ví dụ hai.",
    }
    action = ["Ví dụ một.", "Ví dụ hai."]
    assert m["match"]({"A": p}, "A", action)
    p[field] = "Ví dụ một." if field == "reply" else ["missing"]
    assert not m["match"]({"A": p}, "A", action)


def test_withdrawal_lowers_coverage_without_fallback_to_another_claim(monkeypatch):
    # Use a minimal mock for the raw HTML check only. The real bytes stay out of Git.
    original = m["E"]["Review"]
    expected = m["audit"]()

    def fixture_review(raw):
        assert raw is True
        review = original()
        review.raw = True
        return review

    monkeypatch.setitem(m["E"], "Review", fixture_review)
    assert m["audit"](True) == expected
    gone = m["audit"](True, revoked=tuple(sorted(original().ids)))
    for model in gone["counts"].values():
        total = model["ALL"]
        assert total["matched_gap"] == total["matched"]
        assert total["publishable"] == total["matched_direct_draft"] == 0
