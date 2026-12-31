"""Window boundaries, independent delivery, missingness and exact notification thresholds."""

import pytest

from phisinglenai.observability.alerts import evaluate
from phisinglenai.observability.projection import project
from phisinglenai.observability.reconcile import dispatch
from phisinglenai.observability.rollups import latency, ratio
from phisinglenai.observability.service import Telemetry


def signals(n=120, failures=2, p95=151, earlier=152, previous_n=100, **overrides):
    def sample(n, ms):
        return dict(
            completed=n,
            rate_5xx=ratio(failures, n),
            assessments=n,
            full_requests=n,
            degraded_rate=0.3,
            modes=[dict(mode=k, n=n, p95_ms=ms) for k in ("B1", "B3", "B4")],
        )

    ops = dict(timeout_rate=0.05, sent=50, enabled_lookups=50, lookup_error_rate=0.02, billed=49)
    ops.update(overrides)
    long = dict(
        ingress={"coverage": 0.99, "expected": 100},
        collector_age_s=0,
        stale=False,
        queue=dict(oldest_s=300, outbox_pending=1, object_purges=0, failed_purge=0, exhausted=0),
    )
    return {
        r.rule: r
        for r in evaluate(
            sample(n, p95),
            sample(previous_n, earlier),
            long,
            ops,
            dict(assessments=180, full_requests=120, degraded_rate=0.2),
            critical=["PRIVACY_BREACH"],
            spend=8,
            budget=10,
        )
    }


def test_ratios_percentiles_and_boundaries():
    assert ratio(0, 0) is None and ratio(0, 1) == 0
    assert latency([None]) == {"n": 0, "p50_ms": None, "p95_ms": None, "p99_ms": None}
    assert latency(range(1, 101)) == {"n": 100, "p50_ms": 50, "p95_ms": 95, "p99_ms": 99}
    actual = signals()
    assert actual["HTTP_5XX"].firing and actual["P95_B1"].firing and not actual["P95_B3"].firing
    assert actual["DEGRADED_INCREASE"].firing and actual["DAILY_BUDGET"].firing
    assert not any(actual[k].firing for k in ("TRACE_GAPS", "LOOKUP_ERROR", "LLM_TIMEOUT", "OUTBOX_AGE"))
    assert not signals(n=100, failures=1)["HTTP_5XX"].firing
    assert signals(n=30)["HTTP_5XX"].status == "INSUFFICIENT"
    assert signals(n=0)["PRIVACY_BREACH"].firing
    assert signals(previous_n=99)["P95_B1"].firing is None
    assert not signals(earlier=150)["P95_B1"].firing
    assert signals(p95=501, earlier=501)["P95_B3"].firing
    assert signals(sent=49, timeout_rate=0.9)["LLM_TIMEOUT"].firing is None
    assert signals(lookup_error_rate=0.021)["LOOKUP_ERROR"].firing
    assert signals(timeout_rate=0.051)["LLM_TIMEOUT"].firing


def test_reservations_cannot_substitute_for_ack():
    def item(status, **extra):
        row = dict(
            sent_count=int(status != "RESERVED"),
            status=status,
            model_version="model-1",
            prompt_version="m9-1",
            late=False,
            validated=False,
            received_at=None,
            ack=False,
            cost=None,
            tokens=None,
            elapsed_ms=None,
            orphan=False,
        )
        return row | extra

    rows = [
        item("RESERVED"),
        item("SENT"),
        item("TIMEOUT"),
        item("SUCCESS", cost=0, tokens=0),
        item("TIMEOUT", late=True, received_at=True, elapsed_ms=4500),
    ]
    data = dispatch(rows, 6)
    assert data["reserved"] == 5 and data["committed"] == 4 and data["sent"] == 2
    assert data["unknown"] == 2 and data["timeout"] == 2 and data["late_discarded"] == 1
    assert data["timeout_rate"] == 0.5 and data["coverage"] == 0.5
    assert data["cost"] == data["tokens"] == 0 and data["delivery_coverage"] == 0.5
    assert data["zero"] + data["one"] + data["unconfirmed"] == data["n"]
    empty = dispatch(rows[:3], 3)
    assert empty["cost"] is empty["tokens"] is empty["coverage"] is empty["timeout_rate"] is None


def test_out_of_order_duplicates_gap_wrong_parent_and_untrusted_data():
    trace = Telemetry().start("analyze")
    trace.stage("bundle_selected", 503)
    trace.finish(503)
    first, mid, last = trace._events
    assert project([last, mid, first, mid]).entry["complete"]
    for incomplete in (
        [first, mid],
        [first, last],
        [mid, last],
        [first, mid | {"parent_span_id": None}, last],
    ):
        attempt = project(incomplete)
        assert attempt.entry["status"] == "PARTIAL" and not attempt.entry["complete"]
        assert "TIMEOUT" not in str(attempt.entry)
    with pytest.raises(ValueError):
        project([first, mid, mid | {"status": "OK"}, last])
    with pytest.raises(ValueError):
        project([first, mid | {"data_redacted": {"operation": "analyze", "url": "synthetic"}}, last])


def test_citation_identifier_grammar_keeps_reviewed_dotted_versions():
    from phisinglenai.observability.projection import safe_refs

    refs = ["ITEM:kb.2026:guard.one", "CARD:vn1:card-01", "E17"]
    assert (
        safe_refs(
            refs
            + [
                "ITEM:kb:secret text",
                "ITEM:kb:../docs",
                "CARD:kb:javascript:",
                "ITEM:kb:https://private.example",
                "E1",
                "body",
                None,
            ]
        )
        == refs
    )


def test_worker_rejects_partial_or_invalid_budget_configuration():
    import pytest

    from phisinglenai.observability.worker import _budget

    assert _budget({}) == (None, None)
    assert _budget({"OPS_PRICED_MODEL": "model-A", "OPS_DAILY_BUDGET": "0.75"}) == ("model-A", 0.75)
    for price in ("inf", "NaN", "-1", "0", "bad", ""):
        with pytest.raises(ValueError):
            _budget({"OPS_PRICED_MODEL": "model-A", "OPS_DAILY_BUDGET": price})
    with pytest.raises(ValueError):
        _budget({"OPS_DAILY_BUDGET": "10"})
