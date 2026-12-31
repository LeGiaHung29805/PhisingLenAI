"""Keep partial I01–I10 controls explicit. Never promote draft sources on expiry."""

import json
import runpy
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "eval/agents/vn_scope7_1"
lab = runpy.run_path(str(HERE / "guard_coverage.py"))


def test_guard_surface_replay_does_not_release_or_publish():
    report = lab["run"]()
    assert report == json.loads(lab["TARGET"].read_text(encoding="utf8"))
    assert report["checks"] == {
        "I01": 36,
        "I02": 36,
        "I03": 42,
        "I04": 126,
        "I05": 30,
        "I06": 36,
        "I07": 36,
        "I08": 42,
        "I09": 36,
        "I10": 36,
    }
    assert report["decision"] == "HOLD"
    assert report["runtime_I_01"] == "NOT_RUN" and report["external_requests"] == 0
    assert (
        report["agent_clean_runs"] == 180
        and report["expired_denied"] == report["clean_draft_checks"] == 42
    )
    assert not report["publication"] and lab["PRIVATE"] not in str(report)


def test_synthetic_plan_rejection_is_detected_not_hidden(monkeypatch):
    monkeypatch.setitem(lab["BRIEF"], "validate", lambda *_: "OK")
    with pytest.raises(ValueError, match="invalid plan"):
        lab["packet_checks"]()


def test_manifest_guard_rejects_any_extra_field(monkeypatch):
    def unchecked(path):
        return json.loads(path.read_text(encoding="utf8"))

    monkeypatch.setitem(lab["RAG"], "pinned", unchecked)
    with pytest.raises(ValueError, match="altered manifest admitted"):
        lab["evidence_checks"](False)


def test_wrong_cache_and_wrong_visibility_do_not_silently_pass(monkeypatch):
    idx = lab["RAG"]["Index"]
    monkeypatch.setattr(
        idx, "check_before_display", lambda self, previous, *args, **kwargs: previous
    )
    with pytest.raises(ValueError, match="private cache"):
        lab["evidence_checks"](False)
