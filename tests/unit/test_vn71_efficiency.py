"""Synthetic clock, no provider. Preserve missing evidence and quota attribution."""

import json
import runpy
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "eval/agents/vn_scope7_1"
lab = runpy.run_path(str(HERE / "quota_lab.py"))
eff = lab["EFF"]
Pilot, Hold, Receipt = lab["Pilot"], lab["Hold"], lab["Receipt"]
DAY = lab["DAY"]
flags = {"permitted": True, "amount": 8}
second = {**flags, "confirmed_edit": True, "requested": True}


def test_budget_examples_and_load_scenarios_are_separate_from_the_load_trial():
    report = lab["run"]()
    assert report == json.loads(lab["TARGET"].read_text(encoding="utf8"))
    assert report["provider_calls"] == 0 and len(report["workloads"]) == 16
    ex = report["illustration"]
    assert ex["old"]["C01_per_1000"] == 6 and ex["new"]["C01_per_1000"] == 1
    assert ex["old"]["C04"] == 0.25 and ex["new"]["C04"] == 0.66666667
    assert ex["paired"]["local_replacements"] == 50 and ex["paired"]["base_sent"] == 60
    for w in report["workloads"]:
        stats = w["stats"]
        assert stats["assessments"] == w["owners"] * w["per_owner"]
        assert stats["cut"] + stats["confirmed"] == stats["would_send"]
        assert stats["would_send"] + stats["C02_covered"] == stats["eligible"]
        assert sum(stats["classes"].values()) == stats["assessments"]
        assert stats["unknown_slots"] == 0 and stats["cost_coverage"] == 1
        assert stats["charges"]["TST"]["known_minor"] == 6 * stats["confirmed"]
    assert report["workloads"][-1]["stats"]["cut"] == 1190


def test_unknown_cost_missing_terminal_and_known_policy_breach_stay_visible():
    summarized = eff["summarize"]
    rows = [
        Receipt(1, 1, 2, True, "SENT", (11,), currency="TST"),
        Receipt(2, 1, 2, True, "SENT", (3, None), currency="TST"),
        Receipt(3, 2, 2, True, "UNRESOLVED", unknown=1),
        Receipt(4, 3, 1, True, "FALLBACK", (2, 2), unknown=1, currency="ABC"),
        Receipt(5, 4, 0, False, "LOCAL"),
    ]
    result = summarized(rows)
    assert result["classes"] == {"0": 1, "1": 1, "2": 1, "unknown": 1, "over_cap": 1}
    assert result["confirmed"] == 5 and result["unknown_slots"] == 2
    assert result["C01_per_1000"] == 1000 and result["C01_upper_per_1000"] == 1400
    assert result["C05"] == 0.5 and result["C05_upper"] == 0.75
    assert result["charges"]["TST"] == {
        "known_minor": 14,
        "complete_assessments": 1,
        "mean_complete_minor": 11,
    }
    assert result["charges"]["ABC"]["mean_complete_minor"] is None
    assert result["cost_coverage"] == round(1 / 3, 8)
    for k in ("C01_per_1000", "C02", "C04", "C05", "cost_coverage"):
        assert summarized([])[k] is None
    with pytest.raises(ValueError):
        summarized([rows[0], rows[0]])
    assert (
        summarized([Receipt(7, 2, 1, True, "UNRESOLVED", unknown=2)])[
            "possible_over_cap"
        ]
        == 1
    )


def test_quota_is_not_template_savings_and_unknown_blocks_savings_claim():
    paired = eff["paired_avoidance"]

    def rec(i, path):
        return Receipt(
            i,
            i,
            2,
            True,
            path,
            (None,) if path == "SENT" else (),
            int(path == "UNRESOLVED"),
        )

    assert paired([(rec(1, "SENT"), rec(1, "QUOTA"))])["C03"] == 0
    assert paired([(rec(1, "SENT"), rec(1, "UNRESOLVED"))])["C03"] is None
    assert (
        paired(
            [(rec(1, "SENT"), rec(1, "COMPOSE")), (rec(2, "TEMPLATE"), rec(2, "SENT"))]
        )["C03"]
        == 0
    )
    with pytest.raises(ValueError):
        paired([(rec(1, "SENT"), rec(2, "TEMPLATE"))])
    with pytest.raises(ValueError):
        eff["summarize"]([Receipt(0, 1, 1, True, "TEMPLATE", (None,))])


@pytest.mark.parametrize(
    "option",
    [
        {},
        {"amount": True, "permitted": True},
        {"amount": 8, "permitted": 1},
        {"amount": 0, "permitted": True},
    ],
)
def test_missing_configuration_fails_closed(option):
    assert Pilot(8).grant(0, 1, 1, 1, "A", **option) == "LOCAL"
    assert Pilot().grant(0, 1, 1, 1, "A", **flags) == "LOCAL"


def test_midnight_switch_and_only_one_new_explicit_change():
    gate = Pilot(80)
    a = gate.grant(DAY - 1, 1, 1, 1, "A", **flags)
    assert isinstance(a, Hold)
    assert gate.grant(DAY, 1, 1, 2, "B", **second) == "NO_SECOND"
    gate.finish(DAY, a, "SUCCESS", cost=4)
    assert gate.spent[0] == 4 and gate.spent[1] == 0 and gate.held[0] == 0
    assert gate.grant(DAY, 1, 1, 1, "B", **second) == "NO_SECOND"
    assert gate.grant(DAY, 1, 1, 2, "A", **second) == "NO_SECOND"
    assert gate.grant(DAY, 1, 1, 2, "B", **flags) == "NO_SECOND"
    assert gate.grant(DAY, 1, 1, 2, "B", **flags, requested=True) == "NO_SECOND"
    assert gate.grant(DAY, 1, 1, 2, "B", **flags, confirmed_edit=True) == "NO_SECOND"
    assert gate.grant(DAY, 2, 1, 2, "B", **second) == "SCOPE"
    b = gate.grant(DAY, 1, 1, 2, "B", **second)
    assert b.slot == 2
    gate.finish(DAY, b, "SUCCESS", cost=7)
    assert gate.grant(DAY * 2, 1, 1, 3, "C", **second) == "CAP"
    assert gate.spent == {0: 4, 1: 7}


@pytest.mark.parametrize("end", ["TIMEOUT", "UNKNOWN", "CANCELLED", "ERROR", "ABSTAIN"])
def test_no_budget_refund_after_grant_or_retry_for_any_failed_first_call(end):
    gate = Pilot(8)
    a = gate.grant(0, 4, 1, 1, "first", **flags)
    assert gate.grant(0, 4, 2, 1, "retry", **flags) == "MONEY"
    gate.finish(1, a, end, cost=3 if end in ("ERROR", "ABSTAIN") else None)
    assert gate.grant(2, 4, 1, 2, "new", **second) == "NO_SECOND"
    assert gate.daily[0] == gate.owned[0, 4] == 1
    if end in {"TIMEOUT", "UNKNOWN"}:
        assert gate.held[0] == 8
        gate.reconcile(a, 4)
        assert gate.spent[0] == 4
        with pytest.raises(ValueError):
            gate.reconcile(a, 0)
    assert gate.held[0] == 0
    with pytest.raises(ValueError):
        gate.finish(2, a, "SUCCESS", 0)


def test_limits_on_in_flight_window_owner_and_cancelled_reservations():
    gate = Pilot(100)
    active = [gate.grant(0, i, i, 0, "first", **flags) for i in range(4)]
    assert gate.grant(0, 4, 4, 0, "first", **flags) == "IN_FLIGHT"
    for item in active:
        gate.finish(0, item, "CANCELLED")
    a = gate.grant(0, 0, 10, 0, "new", **flags)
    gate.finish(0, a, "CANCELLED")
    assert gate.grant(0, 0, 11, 0, "new", **flags) == "OWNER"
    for i in range(5):
        a = gate.grant(0, 20 + i, 20 + i, 0, "first", **flags)
        gate.finish(0, a, "CANCELLED")
    assert gate.grant(59, 42, 42, 0, "first", **flags) == "ROLLING_MINUTE"
    assert isinstance(gate.grant(60, 42, 42, 0, "first", **flags), Hold)
    with pytest.raises(ValueError):
        gate.advance(59)


def test_circuit_requires_service_health_and_a_single_eligible_probe():
    gate = Pilot(200)
    for i in range(5):
        a = gate.grant(i, i, i, 1, "A", **flags)
        gate.finish(i, a, "ERROR", 3)
    assert gate.grant(303, 10, 10, 1, "A", **flags, healthy=True) == "CIRCUIT"
    assert gate.grant(304, 10, 10, 1, "A", **flags) == "CIRCUIT"
    probe = gate.grant(304, 10, 10, 1, "A", **flags, healthy=True)
    assert isinstance(probe, Hold) and probe.probe
    assert gate.grant(304, 11, 11, 1, "A", **flags, healthy=True) == "CIRCUIT"
    gate.finish(305, probe, "TIMEOUT")
    assert gate.grant(604, 11, 11, 1, "A", **flags, healthy=True) == "CIRCUIT"
    healthy = gate.grant(605, 11, 11, 1, "A", **flags, healthy=True)
    gate.finish(606, healthy, "SUCCESS", 2)
    assert isinstance(gate.grant(606, 12, 12, 1, "A", **flags), Hold)
