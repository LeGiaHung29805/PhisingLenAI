"""Deterministic Gate 2 arithmetic, independent of vendor runtimes or a database."""
from decimal import Decimal

import pytest

from phisinglenai.verification.policy import Fact, latest, shadow


@pytest.mark.parametrize("code,expected", list(enumerate((".70", ".68", ".76", ".58", ".58", ".73", ".68"), 1)))
def test_only_reviewed_independent_yes_contributes(code, expected):
    event = f"CTX_R0{code}"
    score = Decimal(".58")
    confirmed = Fact(event, 1, "YES", True)
    assert shadow(score, latest([])) is None
    assert shadow(score, latest([confirmed, confirmed])) == Decimal(expected)
    for value in ("NO", "UNKNOWN"):
        assert shadow(score, latest([Fact(event, 2, value, True), confirmed])) == score
    assert shadow(score, latest([Fact(event, 2, "YES", False), confirmed])) == score
    assert shadow(score, latest([confirmed, Fact(event, 2, None, False)])) is None


def test_shadow_is_capped():
    changes = [Fact("CTX_R03", 1, "YES", True), Fact("CTX_R06", 2, "YES", True)]
    assert shadow(Decimal(".84"), latest(changes)) == 1
