"""Reference judgments kept out of the retrieval index. No HTML needed in public CI."""
from datetime import datetime, timezone
from pathlib import Path
import runpy

import pytest

ROOT = Path(__file__).resolve().parents[2]
RAG = runpy.run_path(str(ROOT/"eval/agents/vn_scope3/rag.py"))
Index = RAG["Index"]


@pytest.mark.parametrize("topic,code,source,locator,category", [
    ("DELIVERY", "MULTIPLE", "EX003", 21, "CONTEXT_ONLY"),
    ("PUBLIC", "GRANTED", "EX021", 16, "CONTEXT_ONLY"),
    ("JOB", "UNPAID", "VN064", 22, "CONTEXT_ONLY"),
    ("SHOP", "IN_APP", "VN006", 107, "ACTION_CANDIDATE"),
    ("SOCIAL", "SCANNED", "VN060", 147, "CONTRAST_ONLY"),
    ("EDU", "DOC_LOCAL", "VN041", 171, "ACTION_CANDIDATE"),
    ("EDU", "SELF", "VN041", 172, "ACTION_CANDIDATE"),
    ("TRAVEL", "FOUND", "EX006", 103, "CONTEXT_ONLY"),
    ("INVEST", "FEE_DEDUCT", "EX002", 17, "CONTRAST_ONLY"),
    ("LOAN", "OWN", "EX011", 22, "CONTEXT_ONLY"),
    ("REWARD", "BUY_MORE", "EX010", 100, "CONTEXT_ONLY"),
    ("RECOVERY", "ACCESS_DENIED", "EX011", 47, "ACTION_CANDIDATE"),
])
def test_source_and_support(topic, code, source, locator, category):
    hit = Index(fixture=True).lookup(topic, code)
    assert hit["reason"] == category
    assert (hit["source"], hit["locator"]) == (source, locator)
    assert hit["action_supported"] == (category == "ACTION_CANDIDATE")
    assert bool(hit["claim"]) == hit["action_supported"]
    assert not hit["raw_verified"] and not hit["publishable"]
    assert Index().lookup(topic, code) == RAG["denied"]("UNPUBLISHED")


def test_mismatched_action_abstains_even_if_its_source_is_known():
    idx = Index(fixture=True)
    wrong = "Đối chiếu nơi tiếp nhận với trường qua kênh tự tìm."
    assert idx.lookup("EDU", "SELF", action=wrong)["action_supported"]
    assert idx.lookup("EDU", "DOC_LOCAL", action=wrong) == RAG["denied"]("ACTION_MISMATCH")
    for topic,code in [("BANK","PENDING"), ("SHOP","FULL_REFUND"), ("BANK","SELF"),
                       ("SOCIAL","UNKNOWN"), ("EDU",["SELF"])]:
        assert idx.lookup(topic,code) == RAG["denied"]("NO_LOCATOR")


def test_late_changes_and_private_context():
    idx = Index(fixture=True)
    args = "EDU","DOC_LOCAL"
    old = idx.lookup(*args)
    assert idx.check_before_display(old,*args) == old
    for kwargs in ({"confirmed":False}, {"same_event":False}, {"visibility":"PRIVATE"},
                   {"release":"invalid"}, {"at":datetime(2026,12,26,12,tzinfo=timezone.utc)},
                   {"at":RAG["END"]}, {"at":datetime(2026,12,26,14)}):
        out = idx.check_before_display(old,*args,**kwargs)
        assert out["status"] == "ABSTAIN" and out["source"] is None and "url" not in out
    assert idx.check_before_display(dict(old,locator=172),*args)["status"] == "ABSTAIN"
    idx.revoke("VN041")
    assert idx.lookup("EDU","SELF") == RAG["denied"]("REVOKED")
    assert idx.check_before_display(old,*args) == RAG["denied"]("REVOKED")


def test_tampered_release_refused(tmp_path):
    file = tmp_path/"sources.json"
    file.write_text('{"review":"PUBLISHED"}',encoding="utf-8")
    with pytest.raises(ValueError,match="manifest mismatch"):
        RAG["pinned"](file)


def test_corpus_and_fixture_grants():
    assert RAG["benchmark"]()["totals"]==dict(
        located=42,direct=4,contrast=3,no_locator=6,production_denials=48,negative_denials=294,late_denials=42
    )


def test_raw_is_never_silently_downgraded(tmp_path):
    with pytest.raises(FileNotFoundError):
        Index(fixture=True, raw=tmp_path)
