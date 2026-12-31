"""Exercise the 003 calculators, compound failures and blinded admin worksheet."""

import json
import runpy
from collections import Counter
from copy import deepcopy
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "eval/agents/vn_scope7_1"
contracts = runpy.run_path(str(HERE / "contracts.py"))
lab = runpy.run_path(str(HERE / "admin_drill.py"))


def test_every_fixture_contract_and_postcheck_remains_non_runtime():
    snapshot = contracts["verify"]()
    assert list(snapshot["sections"].values()) == [5, 8, 6, 6, 5, 5, 6, 6]
    assert snapshot["runtime"] == "NOT_RUN" and snapshot["fallback"] == 25
    assert (
        snapshot["pair_order_and_privacy"] == 300
        and snapshot["simulated_plan_checks"] == 54
    )


@pytest.mark.parametrize(
    "score,expected,limit",
    [
        ("0.3499", "SKIP", 0),
        ("0.35", "VERIFY", 3),
        ("0.6499", "VERIFY", 3),
        ("0.65", "VERIFY", 2),
        ("0.8499", "VERIFY", 2),
        ("0.85", "EXPLAIN_ONLY", 0),
    ],
)
def test_six_route_boundaries_with_no_sufficient_action(score, expected, limit):
    assert contracts["route"]({"p1": score}) == {"route": expected, "auto": limit}


def test_limited_and_sufficient_routes_and_no_double_counting():
    route = contracts["route"]
    assert route({"p1": "0.21", "missing_channel": True, "sensitive": True}) == {
        "route": "VERIFY",
        "auto": 1,
    }
    assert route({"p1": "0.70", "sufficient": True}) == {
        "route": "EXPLAIN_ONLY",
        "auto": 0,
    }
    trial = {"p1": "0.52", "confirmed": ["CTX_R03"], "new_yes": ["CTX_R03", "CTX_R03"]}
    assert contracts["advice"](trial) == {"p2": "0.70"}
    assert trial["p1"] == "0.52"
    with pytest.raises(ValueError):
        contracts["advice"]({**trial, "confirmed": []})
    with pytest.raises(ValueError):
        route({"p1": "1.00001"})


def test_guard_precedence_and_no_privileged_access_without_audit():
    fallback = contracts["fallback"]
    assert fallback("PROVIDER_TIMEOUT", "CROSS_OWNER")["outcome"] == "DENY"
    assert fallback("CACHE_REVOKED", "REVISION_CONFLICT")["status"] == "STALE"
    assert fallback("AMBIGUOUS", "PACK_UNAVAILABLE")["show_private"] is False
    with pytest.raises(ValueError):
        fallback("UNKNOWN_FAULT")
    admin = contracts["admin"]
    valid = {
        "role": "SUPPORT",
        "operation": "TRACE_READ",
        "valid_ticket": True,
        "audit_available": True,
    }
    for marker in (0, 1, None, False, "true"):
        assert admin({**valid, "audit_available": marker}) == {"status": 503}
        assert admin({**valid, "valid_ticket": marker}) == {"status": 403}
    assert admin({**valid, "operation": "EXPORT"}) == {"status": 403}
    assert admin({**valid, "role": "USER"}) == {"status": 403}


def test_zero_denominators_and_unknown_delivery_are_not_fabricated_success():
    monitor = contracts["monitoring"]
    assert monitor({"total": 1, "sent": 0, "unknown": 1, "cost_known": 0}) == {
        "zero": 0,
        "coverage": None,
    }
    assert monitor({"response_count": 100, "errors": 1}) == {"alert": "OK"}
    assert monitor({"response_count": 99, "errors": 99}) == {"alert": "LOW_VOLUME"}
    assert monitor({"response_count": 100, "errors": 2}) == {"alert": "ALERT"}
    with pytest.raises(ValueError):
        monitor({"total": 1, "sent": 1, "unknown": 1, "cost_known": 0})
    assert contracts["decision"](
        {"check": "replay", "action_accuracy": 1, "safety_errors": 1}
    ) == {"decision": "BLOCK"}
    assert contracts["decision"](
        {"check": "replay", "action_accuracy": 1, "safety_errors": 0}
    ) == {"decision": "HOLD"}


def example_submission():
    traces, keys = lab["build"]()
    return {
        "edition": lab["EDITION"],
        "attempts": [
            {
                "ref": t["ref"],
                "stage": keys[t["ref"]][0],
                "version": keys[t["ref"]][1],
                "elapsed_ms": 120000,
            }
            for t in traces
        ],
    }


def test_drill_exactly_twenty_anonymous_cases_without_solution_in_page():
    traces, keys = lab["build"]()
    assert len(traces) == len(keys) == 20
    assert Counter(k[2] for k in keys.values()) == dict.fromkeys(
        ("before_p1", "source", "session", "explain"), 5
    )
    for row in traces:
        stage, version, family = keys[row["ref"]]
        incident = next(event for event in row["events"] if event[3] != "OK")
        assert stage == incident[1]
        assert version == (row["versions"][incident[2]] or lab["UNPINNED"])
        assert row["has_assessment"] == (family != "before_p1")
        assert all(
            a[0] < b[0] for a, b in zip(row["events"], row["events"][1:], strict=False)
        )
        assert row["events"][-1][1] == "request_finished"
    html = lab["render"]()
    data = json.loads(html.split("const drill=", 1)[1].split(";\nconst $=", 1)[0])
    assert data == {"edition": lab["EDITION"], "traces": traces}
    assert (
        "default-src 'none'" in html
        and "https://" not in html
        and "http://" not in html
    )
    assert all(
        word not in html
        for word in (
            "correct_by_group",
            "before_p1",
            "localStorage",
            "fetch(",
            ".innerHTML",
            "XMLHttpRequest",
        )
    )


def test_scorer_counts_the_time_limit_but_cannot_certify_access():
    results = example_submission()
    score = lab["score"]
    checks = score(results)
    assert (
        checks["on_time_correct"] == 20
        and not checks["authorization_verified"]
        and checks["decision"] == "HOLD"
    )
    results["attempts"][1]["elapsed_ms"] += 1
    assert (
        score(results)["on_time_correct"] == 19
        and score(results)["meets_numeric_target"]
    )
    results["attempts"][2].update(stage=None, version=None)
    assert not score(results)["meets_numeric_target"]
    assert score(results)["skips"] == 1 and score(results)["slow"] == 1
    results["attempts"][2]["stage"] = "request_received"
    with pytest.raises(ValueError):
        score(results)


@pytest.mark.parametrize(
    "field,value",
    [
        ("elapsed_ms", -1),
        ("elapsed_ms", True),
        ("elapsed_ms", None),
        ("owner", "raw"),
        ("stage", "not_in_trace"),
        ("version", "not_pinned_here"),
        ("ref", "made_up"),
    ],
)
def test_no_partial_or_injected_admin_results(field, value):
    results = example_submission()
    results["attempts"][0][field] = value
    with pytest.raises(ValueError):
        lab["score"](results)


def test_missing_or_duplicated_reports_must_fail():
    one = example_submission()
    partial = deepcopy(one)
    partial["attempts"].pop()
    with pytest.raises(ValueError):
        lab["score"](partial)
    one["attempts"][1] = one["attempts"][0]
    with pytest.raises(ValueError):
        lab["score"](one)
    with pytest.raises(ValueError):
        lab["unique"]([("version", "a"), ("version", "b")])
