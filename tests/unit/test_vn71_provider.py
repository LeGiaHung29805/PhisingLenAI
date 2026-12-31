"""Validate post-hoc provider experiments separately from the locked comparison."""

import json
import runpy
from pathlib import Path

import pytest

DIR = Path(__file__).resolve().parents[2] / "eval/agents/vn_scope7_1"
audit = runpy.run_path(str(DIR / "provider_audit.py"))
cal = runpy.run_path(str(DIR / "calibrate_profiles.py"))
agent = runpy.run_path(str(DIR / "agent.py"))


def read(name):
    return json.loads((DIR / name).read_text(encoding="utf8"))


def test_profile_floor_uses_old_openings_only_and_reproduces_all_scores():
    output = cal["run"]()
    assert output == read("profile-calibration.json")
    assert output["distinct_openings"] == 1680
    assert not set(output["development"]) & set(
        output["older_replay"] + output["focused_replay"]
    )
    for name, by_set in output["providers"].items():
        for key, g in by_set.items():
            assert g["stock"]["floor"] == 0.68
            assert g["exploratory"]["floor"] == audit["FLOORS"][name]
            for row in g.values():
                assert 0 <= row["top1"] <= row["hit5"] <= row["positives"]
                assert row["controls_with_priority"] <= row["controls"]
                if key == "focused_replay":
                    assert row["balanced"] is None and row["controls"] == 0
                else:
                    assert row["positives"] == 180 and row["controls"] == 540


def test_no_missing_class_can_choose_a_floor():
    with pytest.raises(ValueError):
        cal["choose"]([([], {"FEE_DEDUCT"})], {"FEE_DEDUCT"})
    with pytest.raises(ValueError):
        cal["choose"]([([], set())], {"FEE_DEDUCT"})
    with pytest.raises(ValueError):
        cal["summary"]([([], {"NOT_A_CARD"})], 0.5, {"FEE_DEDUCT"})


@pytest.mark.parametrize("name", ["google", "local"])
def test_trial_never_reuses_hints_from_another_policy(name):
    index = audit["select"](agent, name)
    lab = audit["FloorTrial"](index, name)
    text = "vừa chuyển một nửa tiền cọc"
    old = index.rank(text)
    fresh = lab.rank(text)
    valid = {"current": True, "authorized": True}
    assert fresh.epoch != old.epoch
    assert not lab.hints(old, "JOB", **valid)
    assert not index.hints(fresh, "JOB", **valid)
    assert not lab.hints(fresh, "JOB", current=True)
    assert not lab.hints(fresh, "JOB", authorized=True)
    empty = lab.rank(text, allowed=set())
    assert empty.status == "MISS" and not empty.profiles and not empty.codes
    assert empty == index.rank(text, allowed=set())
    assert lab.rank(None).status == "ERROR"
    assert lab.rank(text, strategy="rules").status == "OFF"
    assert not lab.hints(fresh, "BANK", **valid)
    assert "PART_PAID" in lab.hints(fresh, "JOB", **valid)
    lab.revoke("PART_PAID")
    assert "PART_PAID" not in lab.rank(text).codes
    assert not lab.hints(fresh, "JOB", **valid)
    assert "PART_PAID" in index.rank(text).codes


def test_controls_do_not_claim_raw_retrieval_was_used_as_an_answer():
    official = read("results.json")
    stock = read("provider-audit.json")
    lab = read("provider-floor-replay.json")
    assert stock["fixed_dense_floor"] == 0.68
    assert lab["experimental_floors"] == audit["FLOORS"]
    assert lab["snapshot"] == stock["snapshot"]
    for report, configs in [(stock, audit["CONFIGS"]), (lab, audit["TRIAL"])]:
        assert report["type"] == "POST_HOC_OFFLINE_ONLY"
        for name, by_route in report["cohorts"].items():
            assert set(by_route) == set(configs)
            assert by_route["google-hybrid"] == stock["cohorts"][name]["google-hybrid"]
            for row in by_route.values():
                assert row["vs_google_hybrid"]["output"] == 0
                if name == "vn_scope7_1":
                    assert row["n"] == 2310 and row["outside_priority_openings"] == 0
                    assert (
                        row["both_interventions_and_recaps"]
                        == official["revisions"]["VN71"]["all/both_branches"]
                    )
                else:
                    assert name == "vn_scope7"
                    assert row["n"] == 2012 and row["outside_priority_openings"] == 180
                    assert not any(
                        v
                        for k, v in row["priority_hits_outside_topic"].items()
                        if k != "top"
                    )
    routes = stock["cohorts"]["vn_scope7_1"]
    assert routes["local-dense"]["retrieval"]["hit5"] == [0, 240]
    sparse = routes["bm25"]["retrieval"]
    assert sparse["with_profile"] == [0, 240]
    assert routes["local-hybrid"]["retrieval"] == {**sparse, "with_profile": [234, 240]}
    assert routes["google-hybrid"]["retrieval"] == official["retrieval"]["VN71"]["top"]
    assert (
        stock["cohorts"]["vn_scope7"]["google-hybrid"]["priority_hits_outside_topic"][
            "top"
        ]
        == 173
    )
