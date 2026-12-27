"""Keep the supplementary evidence separate from inference and reviewer rights."""

import json
import runpy
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "eval/agents/vn_scope5_1"
m = runpy.run_path(str(HERE / "evidence_coverage.py"))
n = runpy.run_path(str(HERE / "review_context.py"))


def test_obligation_coverage_matches_sealed_turns():
    report = m["audit"]()
    assert report == m["load"](m["REPORT"])
    assert report["policy"] == "QUARANTINE"
    for name, by_topic in report["counts"].items():
        for key, result in by_topic.items():
            assert result["publishable"] == 0
            assert result["required"] == (372 if key == "ALL" else 124)
            assert result["required"] == sum(
                result["potential_" + k] for k in ("gap", "context", "direct_draft")
            )
            assert result["matched_direct_draft"] <= result["potential_direct_draft"]
        assert by_topic["ALL"]["potential_direct_draft"] == 79
        assert name in ("VN4", "VN5", "VN51")
    tally = report["counts"]["VN51"]["ALL"]
    assert [tally["matched_" + k] for k in ("direct_draft", "context", "gap")] == [
        60,
        181,
        32,
    ]
    assert report["not_direct_in_matched"]["VN51"]["FEE_DEDUCT/terms"] == 32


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


def test_five_additional_articles_cannot_change_predictions_or_source_rights(tmp_path):
    stats = n["audit"]()
    assert not stats["raw_verified"] and stats["publishable"] == 0
    assert stats["sources"] == 5 and stats["spans"] == 19 and stats["questions"] == 12
    assert stats["scope"] == {
        "CORROBORATION": 3,
        "RELATED": 7,
        "EARLY_WITHDRAWAL_ONLY": 1,
        "UNRESOLVED": 1,
    }
    rows = json.loads(n["read"](n["DOC"]))["review"]
    assert [r["code"] for r in rows if not r["locators"]] == ["FEE_DEDUCT"]
    forged = tmp_path / "forged.json"
    forged.write_text(
        n["read"](n["DOC"]).replace("UNREVIEWED", "PUBLISHED"), encoding="utf8"
    )
    with pytest.raises(ValueError, match="supplement drift"):
        n["audit"](path=forged)
    with pytest.raises(FileNotFoundError):
        n["audit"](raw=True, folder=tmp_path)
    with pytest.raises(ValueError, match="verified bytes"):
        m["bindings"](revoked=("A01",))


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
