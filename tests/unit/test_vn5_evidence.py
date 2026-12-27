"""Negative controls for the offline evidence supplement."""

import json
import runpy
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "eval/agents/vn_scope5"
m = runpy.run_path(str(HERE / "evidence.py"))
Review = m["Review"]
KB = json.loads(m["read"](m["KB"] / "dialogue-kb.json"))["groups"]


def test_quarantine_even_for_known_valid_actions(tmp_path):
    r = Review()
    assert r.counts == {
        "raw_verified": False,
        "sources": 16,
        "spans": 35,
        "steps": 24,
        "levels": {"DIRECT_DRAFT": 16, "GAP": 1, "CONTEXT": 7},
        "publishable": 0,
    }
    for topic, code, _ in r.claims:
        text = KB[topic]["states"][code]["action"]
        assert r.lookup(topic, code, text, reviewer=True, current=True) == {
            "status": "ABSTAIN",
            "publishable": False,
        }
    with pytest.raises(FileNotFoundError):
        Review(raw=True, folder=tmp_path)
    source = tmp_path / "bad.json"
    source.write_text(
        m["read"](m["SOURCE"]).replace("QUARANTINE", "PUBLISHED"), encoding="utf8"
    )
    with pytest.raises(ValueError, match="manifest drift"):
        Review(source=source)


def test_position_bound_to_block_and_subspan():
    digest = m["digest"]
    lines = ["Ví dụ một. Ví dụ hai."]
    ok = {
        "block": 0,
        "block_sha256": digest(lines[0]),
        "begin": 1,
        "end": 2,
        "span_sha256": digest("Ví dụ hai."),
    }
    m["check_position"](ok, lines)
    for key, value in (
        ("begin", 0),
        ("begin", -1),
        ("end", 3),
        ("block", 1),
        ("block_sha256", "bad"),
        ("span_sha256", "bad"),
    ):
        with pytest.raises(ValueError):
            m["check_position"]({**ok, key: value}, lines)


def test_review_revalidates_role_revision_action_and_revocation():
    # Exercise the post-verification branch using only fixture metadata.
    r = Review()
    r.raw = True
    role = {"reviewer": True, "current": True}
    topic, code = "INVEST", "FEE_EXTRA"
    text = KB[topic]["states"][code]["action"]
    args = (topic, code, text)
    candidate = r.lookup(*args, **role)
    assert r.confirm(candidate, *args, **role) == candidate
    assert candidate["status"] == "REVIEW_ONLY" and candidate["publishable"] is False
    assert "http" not in json.dumps(candidate) and text not in json.dumps(
        candidate, ensure_ascii=False
    )
    for invalid in (
        {"current": False},
        {"reviewer": False},
        {"reviewer": 1},
        {"current": None},
    ):
        assert r.confirm(candidate, *args, **(role | invalid))["status"] == "ABSTAIN"
    for invalid in (
        (topic, "DISPLAY", text),
        ("JOB", code, text),
        (topic, code, text + "."),
    ):
        assert r.confirm(candidate, *invalid, **role)["status"] == "ABSTAIN"
    assert r.confirm({**candidate, "steps": []}, *args, **role)["status"] == "ABSTAIN"
    r.revoke("A15")
    assert r.confirm(candidate, *args, **role)["status"] == "ABSTAIN"
    current = r.lookup(*args, **role)
    step = next(s for s in current["steps"] if s["step"] == "stop")
    assert step["level"] == "GAP" and not step["locators"]
    assert not current["publishable"]
