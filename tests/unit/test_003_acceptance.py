"""Guard the runtime register against partial, mixed and unreviewed results."""

import runpy
from pathlib import Path

import pytest

gate = runpy.run_path(
    str(Path(__file__).resolve().parents[2] / "eval/agents/acceptance.py")
)
review = gate["review"]
template = gate["template"]


def receipt(row, status):
    row.update(
        result=status,
        commit="a" * 40,
        run_id="r1",
        version_set="pinned",
        actual="fixture-observation",
        evidence_ref="fixture-evidence",
        trace_ref="trace-redacted",
        audit_ref="audit-redacted",
        reviewer="reviewer-test",
        reviewed_at="2026-12-26T16:00:00Z",
    )


def test_offline_runs_cannot_certify_the_runtime():
    report = template()
    stats = review(report)
    assert stats["counts"] == {"NOT_RUN": 62, "HOLD": 0, "BLOCK": 0, "PASS": 0}
    assert set(stats["stages"].values()) == {"HOLD"}
    assert stats["decision"] == "HOLD"
    report["scope"] = "VN-SCOPE-7.1"
    with pytest.raises(ValueError):
        review(report)


def test_gate_never_approves_and_keeps_local_failures_visible():
    report = template()
    for row in report["cases"]:
        receipt(row, "PASS")
    assert review(report)["decision"] == "REVIEW_REQUIRED"
    target = next(x for x in report["cases"] if x["case_id"] == "M-01")
    receipt(target, "HOLD")
    assert review(report)["decision"] == "HOLD"
    receipt(target, "BLOCK")
    receipt(report["cases"][0], "HOLD")
    stats = review(report)
    assert stats["decision"] == "BLOCK"
    assert stats["stages"]["operations"] == stats["stages"]["guidance"] == "BLOCK"
    assert stats["stages"]["state"] == "HOLD"
    assert stats["stages"]["context"] == "REVIEW_REQUIRED"


@pytest.mark.parametrize(
    "update",
    [
        {"reviewer": None},
        {"reviewed_at": "2026-12-27"},
        {"evidence_ref": ""},
        {"trace_ref": "private user text"},
        {"audit_ref": "http://not-a-ref.test"},
        {"actual": "contact@example.test"},
        {"commit": "a" * 12},
        {"case_id": "Q-01"},
        {"expected": "changed"},
        {"input_ref": "other fixture"},
        {"result": "OK"},
        {"result": "NOT_RUN"},
        {"version_set": "mixed"},
        {"run_id": "different"},
        {"commit": "b" * 40},
        {"raw": True},
    ],
)
def test_no_implicit_pass_from_invalid_metadata(update):
    report = template()
    for row in report["cases"][:2]:
        receipt(row, "PASS")
    report["cases"][0].update(update)
    with pytest.raises(ValueError):
        review(report)


def test_missing_receipts_duplicates_and_unknown_ids_fail_closed():
    report = template()
    report["cases"][0]["result"] = "PASS"
    with pytest.raises(ValueError):
        review(report)
    report = template()
    report["cases"].pop()
    with pytest.raises(ValueError):
        review(report)
    report = template()
    report["cases"][0] = report["cases"][1]
    with pytest.raises(ValueError):
        review(report)
    with pytest.raises(ValueError):
        gate["unique_fields"]([("result", "HOLD"), ("result", "PASS")])
