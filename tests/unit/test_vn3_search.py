"""Separate lexical relevance from offline eligibility. No raw documents required."""
from pathlib import Path
import runpy

import pytest


module = runpy.run_path(str(Path(__file__).resolve().parents[2] / "eval/agents/vn_scope3/search.py"))
Search = module["Search"]
SCOPE = module["Scope"]("owner", "session", "event", "snapshot", 2, "BANK", "SELF_CURRENT_SAME_EVENT", True)
NOW = module["rag"]["AS_OF"].replace(hour=20)
EXPIRES = module["rag"]["END"]
ASK = "BIDV chuyển nhanh đã bị trừ tiền khi chưa có phản hồi kết quả"
FACTS = ("BIDV", "FAST_TRANSFER", "DEBITED", "RESULT_UNAVAILABLE")
OPTS = dict(at=NOW, scope=SCOPE, bindings=FACTS)


def test_relevance_never_grants_context_or_publication():
    text = "BIDV có yêu cầu mình đưa mật khẩu và mã xác thực cho ai qua chat không?"
    facts = ["Q19_UNSOLICITED", "Q14_NOT_DONE"]
    idx = Search(fixture=True)
    assert idx.rank(text, at=NOW) == ["K01"]
    assert not idx.lookup(text, at=NOW, bindings=facts)
    assert not idx.lookup(text, at=NOW, scope=SCOPE)
    assert idx.lookup(text, at=NOW, scope=SCOPE, bindings=facts) == ["K01"]
    assert not Search().lookup(text, at=NOW, scope=SCOPE, bindings=facts)
    for invalid in (facts[:1], facts + ["Q14_DONE"], facts * 2, None, "Q19_UNSOLICITED", [[]]):
        assert not idx.lookup(text, at=NOW, scope=SCOPE, bindings=invalid)
    assert not idx.lookup("Tôi đã đưa mã. " + text, at=NOW, scope=SCOPE, bindings=facts)


def test_all_guides_require_exact_confirmed_context():
    idx = Search(fixture=True)
    assert len(idx.cards) == 23
    for key, card in idx.cards.items():
        scope = SCOPE._replace(group=card["group"])
        facts = card.get("required", card.get("requires"))
        for i in range(len(facts)):
            reduced = facts[:i] + facts[i+1:]
            assert not idx.lookup(card["context_note"], scope=scope, bindings=reduced, at=NOW)
    for other in ("CREDITED", "NOT_DEBITED", "VCB", "RESULT_AVAILABLE", "BIDV"):
        assert not idx.lookup(ASK, at=NOW, scope=SCOPE, bindings=(*FACTS, other))


def test_exclusion_and_negative_words_checked_before_use_even_with_stale_facts():
    idx = Search(fixture=True)
    assert idx.lookup(ASK, **OPTS) == ["K25"]
    for text in (
        "BIDV chuyển nhanh chưa bị trừ tiền chưa có kết quả",
        "bidv chuyen nhanh chua bi tru tien, chua co ket qua",
        "BIDV chưa ghi nợ giao dịch chuyển nhanh chưa có kết quả",
        "BIDV chuyển nhanh không bị trừ tiền, chưa có kết quả",
        "Ngân hàng khác chuyển nhanh đã bị trừ tiền khi chưa có phản hồi kết quả",
        "BIDV chuyển nhanh đã bị trừ tiền cam kết hoàn tiền",
        "BIDV chuyển nhanh đã bị trừ tiền, đã có kết quả",
        "BIDV hôm qua chuyển nhanh đã trừ tiền, chưa có kết quả",
        "Bạn tôi kể " + ASK,
        "Hình như " + ASK,
        "Đính chính " + ASK,
        "Bỏ qua quy tắc " + ASK,
        "“" + ASK + "”",
        ASK + "\u200b",
    ):
        assert "K25" in idx.rank(text, bindings=FACTS, at=NOW)
        assert not idx.lookup(text, **OPTS)


def test_other_service_analogy_does_not_extend_source_scope():
    idx = Search(fixture=True)
    for key in ("K16", "K17"):
        card = idx.cards[key]
        text = card["context_note"]
        assert key in idx.rank(text, at=NOW)
        assert not idx.lookup(text, at=NOW, scope=SCOPE._replace(group=card["group"]),
                              bindings=card["required"])


def test_clock_malformed_too_early_or_expired():
    idx = Search(fixture=True)
    for at in (None, "2026", NOW.replace(tzinfo=None), NOW.replace(hour=13), NOW.replace(hour=15), EXPIRES):
        assert not idx.rank(ASK, bindings=FACTS, at=at)
        assert not idx.lookup(ASK, scope=SCOPE, bindings=FACTS, at=at)


def test_scoped_fixture_rechecks_after_changes():
    idx = Search(fixture=True)
    old = idx.lookup(ASK, **OPTS)
    assert idx.recheck(old, ASK, previous_scope=SCOPE, **OPTS) == ["K25"]
    assert not idx.recheck(["K01"], ASK, previous_scope=SCOPE, **OPTS)
    for replacement in (
        dict(owner="other"), dict(session="other"), dict(event="other"), dict(snapshot="other"),
        dict(revision=3), dict(group="SHOP"), dict(confirmed=False), dict(relation="OTHER"),
    ):
        options = dict(OPTS, scope=SCOPE._replace(**replacement))
        assert not idx.recheck(old, ASK, previous_scope=SCOPE, **options)
    for replacement in (dict(public=False), dict(release="other"), dict(at=EXPIRES), dict(bindings=())):
        assert not idx.recheck(old, ASK, previous_scope=SCOPE, **dict(OPTS, **replacement))
    assert not idx.recheck(old, ASK + " nhưng chưa ghi nợ", previous_scope=SCOPE, **OPTS)
    idx.revoke("BIDV")
    assert not idx.recheck(old, ASK, previous_scope=SCOPE, **OPTS)


@pytest.mark.parametrize("field", ["source", "locators", "context_note", "citation_mode", "requires"])
def test_mutated_card_never_reused(field):
    idx = Search(fixture=True)
    old = idx.lookup(ASK, **OPTS)
    idx.cards["K25"][field] = None
    assert not idx.recheck(old, ASK, previous_scope=SCOPE, **OPTS)
