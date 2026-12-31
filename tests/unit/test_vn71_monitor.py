"""Functional probes on simulated A03/A12 and M1–M3, with no service credentials."""

import json
import runpy
from dataclasses import replace
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "eval/agents/vn_scope7_1"
m = runpy.run_path(str(HERE / "monitor_lab.py"))
Denied = m["Denied"]
DAY = m["DAY"]


@pytest.fixture()
def demo():
    traces, _ = m["DEMO"]["build"]()
    roster = m["Roster"]()
    for i, trace in enumerate(traces):
        m["feed"](roster, trace, i // 2)
    desk = m["Desk"](roster)
    desk.advance(20)
    desk.owners = {t["ref"]: i for i, t in enumerate(traces)}
    return desk, [t["ref"] for t in traces]


def test_late_terminal_does_not_create_a_fictitious_timeout():
    board = m["run"]()
    assert board == json.loads(m["TARGET"].read_text(encoding="utf8"))
    assert board["unique_events"] == 176 and board["duplicate_events"] == 20
    a, b = board["before_backfill"], board["after_backfill"]
    assert a["missing_terminal"] == 1 and a["server_error"] == 4 and a["replied"] == 19
    assert b["missing_terminal"] == 0 and b["server_error"] == 5 and b["complete"] == 20
    assert b["before_p1"] == 5 and a["p95_ms"] == 2461 and b["p95_ms"] == 2419
    assert a["alert"] == b["alert"] == "LOW_VOLUME"


@pytest.mark.parametrize(
    "total,errors,alert",
    [(100, 1, "OK"), (120, 2, "ALERT"), (30, 2, "LOW_VOLUME"), (0, 0, "LOW_VOLUME")],
)
def test_http_windows_use_completed_attempts_only(total, errors, alert):
    rows = [
        {
            "http": 503 if i < errors else 200,
            "complete": True,
            "duration_ms": i + 1,
            "has_assessment": True,
        }
        for i in range(total)
    ]
    rows.extend(
        [
            {
                "http": None,
                "complete": False,
                "duration_ms": None,
                "has_assessment": False,
            }
        ]
        * 100
    )
    out = m["stats"](rows)
    assert (
        out["alert"] == alert
        and out["replied"] == total
        and out["missing_terminal"] == 100
    )
    assert out["http_rate"] == (errors / total if total else None)
    if not total:
        assert out["p95_ms"] is None


def test_reject_unsafe_event_fields_and_event_id_conflicts():
    roster = m["Roster"]()
    row = m["DEMO"]["build"]()[0][0]
    row.update(summary="PRIVATE-CANARY", url="PRIVATE-URL", body="PRIVATE-BODY")
    seq = m["feed"](roster, row, 5, omit=2)
    assert not roster.read(row["ref"])["complete"]
    assert "PRIVATE" not in repr(vars(roster))
    for changed in (
        {"stage": "PRIVATE"},
        {"ref": "DEMO-not-numeric"},
        {"reason": "PRIVATE"},
        {"seq": True},
        {"component": "PRIVATE"},
        {"status": "PRIVATE"},
    ):
        with pytest.raises(Denied):
            roster.add(replace(seq[2], **changed))
    with pytest.raises(Denied):
        roster.add(replace(seq[2], ms=seq[1].ms))
    roster.add(seq[2])
    roster.add(seq[2])
    with pytest.raises(Denied) as conflict:
        roster.add(replace(seq[2], status="ERROR"))
    assert conflict.value.code == 409
    assert roster.read(row["ref"])["complete"] and roster.duplicate == 1
    row["ref"] = "DEMO-153263"
    row["versions"]["model"] = "PRIVATE"
    with pytest.raises(Denied):
        roster.receive(row, 6)


@pytest.mark.parametrize(
    "role", ["USER", "KB_EDITOR", "KB_REVIEWER", "ML_ENGINEER", "RELEASER"]
)
def test_other_roles_cannot_read_support_trace_even_with_id(demo, role):
    desk, refs = demo
    ticket = desk.provision(4, role, refs)
    with pytest.raises(Denied) as err:
        desk.operation(4, ticket, "SUPPORT_CASE", "read", refs=refs[:1])
    assert err.value.code == 403 and desk.audit[-1][-1] == 403


def test_support_compare_scope_ticket_no_export_and_audit_outage(demo):
    desk, refs = demo
    ticket = desk.provision(3, "SUPPORT", refs[:2])
    call = (3, ticket, "SUPPORT_CASE")
    got = desk.operation(*call, "compare", refs=refs[:2])
    assert [r["ref"] for r in got] == refs[:2] and all("summary" not in r for r in got)
    with pytest.raises(Denied):
        desk.operation(*call, "compare", refs=refs[1:3])
    with pytest.raises(Denied):
        desk.operation(3, "BAD", "SUPPORT_CASE", "read", refs=refs[:1])
    with pytest.raises(Denied):
        desk.operation(3, ticket, "AUDIT", "read", refs=refs[:1])
    with pytest.raises(Denied):
        desk.operation(*call, "export", start=0, end=20)
    with pytest.raises(Denied):
        desk.operation(*call, "read", refs=refs[:1], prompt="PRIVATE-CANARY")
    with pytest.raises(Denied):
        desk.operation(*call, "PRIVATE-CANARY")
    assert "PRIVATE-CANARY" not in repr(desk.audit)
    assert [r[-1] for r in desk.audit] == [200, 404, 403, 403, 403, 422, 403]
    desk.available = False
    with pytest.raises(Denied) as blocked:
        desk.operation(*call, "read", refs=refs[:1])
    assert blocked.value.code == 503


def test_snapshot_pages_keep_ties_and_do_not_admit_later_rows(demo):
    desk, refs = demo
    later = "DEMO-986425"
    assert later not in refs
    scope = refs + [later]
    ticket = desk.provision(2, "SUPPORT", scope)
    fields = {"start": 0, "end": 20, "limit": 3}
    call = (2, ticket, "SUPPORT_CASE", "page")
    first = desk.operation(*call, **fields)
    original = [r["ref"] for r in desk.roster.window(0, 20)]
    new = m["DEMO"]["build"]()[0][0]
    new["ref"] = later
    m["feed"](desk.roster, new, 7)
    desk.advance(23)
    handle = first["cursor"]
    with pytest.raises(Denied):
        desk.operation(*call, **fields, cursor=handle, status=200)
    another = desk.provision(5, "SUPPORT", scope)
    with pytest.raises(Denied):
        desk.operation(5, another, "SUPPORT_CASE", "page", **fields, cursor=handle)
    found = []
    current = first
    while current:
        found.extend(r["ref"] for r in current["items"])
        assert current["as_of"] == 20 and not current["partial"]
        current = (
            desk.operation(*call, **fields, cursor=current["cursor"])
            if current["cursor"]
            else None
        )
    assert found == original and later not in found
    assert len(desk.operation(*call, start=0, end=20, limit=100)["items"]) == 21
    assert desk.operation(*call, start=20, end=21)["items"] == []
    for opts in (
        {"start": 0, "end": 8 * DAY},
        {"start": 0, "end": 5, "limit": 101},
        {"start": 0, "end": 5, "email": "private"},
    ):
        with pytest.raises(Denied) as e:
            desk.operation(*call, **opts)
        assert e.value.code == 422
    desk.provision(2, "USER", [])
    assert not desk.cursors
    with pytest.raises(Denied):
        desk.operation(*call, **fields, cursor=handle)


def test_aggregate_uses_distinct_owners_and_masks_complement():
    rows = [
        {"http": c, "ref": i} for i, c in enumerate([200] * 9 + [409] * 5 + [503] * 6)
    ]
    owners = dict(enumerate(range(20)))
    out = m["projected_counts"](rows, owners)
    assert not out["suppressed"] and len(out["cells"]) == 3
    owners[10] = owners[9]
    masked = m["projected_counts"](rows, owners)
    assert masked == {
        "environment": "DEMO",
        "unit": "unique_owners_per_status",
        "suppressed": True,
        "cells": [{"status": 200, "count": 9}],
    }
    owners.pop(0)
    with pytest.raises(Denied):
        m["projected_counts"](rows, owners)


def test_audit_before_download_access_rechecked_once_and_exact_ttl(demo):
    desk, refs = demo
    ticket = desk.provision(1, "AUDITOR", refs)
    call = (1, ticket, "AUDIT")
    job = desk.operation(*call, "export", start=0, end=20)
    desk.available = False
    with pytest.raises(Denied):
        desk.operation(*call, "download", handle=job)
    desk.available = True
    report = desk.operation(*call, "download", handle=job)
    assert "DEMO-" not in json.dumps(report) and "ref" not in report
    with pytest.raises(Denied):
        desk.operation(*call, "download", handle=job)
    short = desk.operation(*call, "export", start=0, end=20)
    desk.advance(919)
    assert short in desk.files
    desk.advance(920)
    assert short not in desk.files
    with pytest.raises(Denied):
        desk.operation(*call, "download", handle=short)
    new = desk.operation(*call, "export", start=0, end=20)
    changed = desk.provision(1, "SUPPORT", refs)
    assert new not in desk.files
    with pytest.raises(Denied):
        desk.operation(1, changed, "SUPPORT_CASE", "download", handle=new)
    assert desk.audit[-1][-1] == 403


@pytest.mark.parametrize("size", [1999, 2000, 2001])
def test_trace_limit_handles_scope_exact_cap_and_empty_tail(size):
    template = m["DEMO"]["build"]()[0][0]
    roster = m["Roster"]()
    refs = [f"DEMO-{n:06d}" for n in range(size)]
    # Unrelated records are more recent but must not consume an in-scope slot.
    for ref in refs + ["DEMO-900000", "DEMO-900001"]:
        roster.receive({**template, "ref": ref}, 100)
        roster.add(m["Step"](ref, 0, 0, "request_received", None, "OK", "OK"))
        roster.add(m["Step"](ref, 1, 1, "request_finished", None, "OK", "HTTP_200"))
    desk = m["Desk"](roster)
    desk.owners = dict(zip(refs, range(size), strict=True))
    desk.advance(123)
    ticket = desk.provision(1, "AUDITOR", refs)
    call = (1, ticket, "AUDIT")
    frame = {"start": 100, "end": 100 + 7 * DAY}
    seen = []
    next_token = None
    while True:
        page = desk.operation(*call, "page", **frame, limit=100, cursor=next_token)
        assert page["partial"] is (size >= 2000) and page["as_of"] == 123
        seen.extend(x["ref"] for x in page["items"])
        next_token = page["cursor"]
        if next_token is None:
            break
        assert len(seen) < 2000
    assert seen == refs[::-1][:2000]
    if size >= 2000:
        with pytest.raises(Denied) as error:
            desk.operation(*call, "export", **frame)
        assert error.value.code == 409 and not desk.files
    else:
        file = desk.operation(*call, "export", **frame)
        data = desk.operation(*call, "download", handle=file)
        assert data["cells"] == [{"status": 200, "count": size}]
    assert desk.operation(*call, "page", start=99, end=100)["items"] == []


def test_old_ticket_or_another_auditor_cannot_use_snapshot_after_permission_change(
    demo,
):
    desk, refs = demo
    original = desk.provision(3, "AUDITOR", refs)
    other = desk.provision(4, "AUDITOR", refs)
    query = {"start": 0, "end": 20}
    cursor = desk.operation(3, original, "AUDIT", "page", limit=1, **query)["cursor"]
    job = desk.operation(3, original, "AUDIT", "export", **query)
    with pytest.raises(Denied) as cross:
        desk.operation(4, other, "AUDIT", "download", handle=job)
    assert cross.value.code == 403 and job in desk.files
    replacement = desk.provision(3, "AUDITOR", refs[:1])
    assert cursor not in desk.cursors and job not in desk.files
    for ticket in (replacement, original):
        with pytest.raises(Denied):
            desk.operation(3, ticket, "AUDIT", "page", limit=1, cursor=cursor, **query)
        with pytest.raises(Denied):
            desk.operation(3, ticket, "AUDIT", "download", handle=job)
    assert [
        item["ref"]
        for item in desk.operation(3, replacement, "AUDIT", "page", **query)["items"]
    ] == refs[:1]
