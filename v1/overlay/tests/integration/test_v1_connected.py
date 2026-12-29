"""Synthetic codebook only. No publication, P1 rewrite or provider permission."""

from datetime import UTC, datetime, timedelta

import pytest
from phisinglenai.agents.context_bridge import Conversation
from phisinglenai.agents.vn_scope8.evidence import SLOTS
from phisinglenai.agents.vn_scope81.evidence import Index
from tests.integration.test_operations import ADMIN, ok, window

from tests.integration.test_trace_detail import DETAIL, grant
from tests.integration.test_verification import READ, case, flow, identity, valid  # noqa: F401


@pytest.mark.parametrize(
    "topic,start,first,edit,second,drop",
    [
        (
            "JOB",
            "Tôi ứng tuyển, tôi đã ứng một nửa tiền cọc.",
            "PART_PAID",
            "Đính chính, tôi chưa chuyển tiền cọc.",
            "UNPAID",
            "Xin xóa phần tiền đặt cọc đã chuyển.",
        ),
        (
            "INVEST",
            "Tôi đầu tư, ngân hàng chưa ghi có.",
            "DISPLAY",
            "Đính chính, tiền đã về tài khoản ngân hàng thật.",
            "CREDITED",
            "Xóa phần tiền vào ngân hàng.",
        ),
        (
            "RECOVERY",
            "Tôi nhờ lấy lại tiền, tôi chưa cấp quyền truy cập máy.",
            "ACCESS_DENIED",
            "Đính chính, tôi đã cấp quyền truy cập thiết bị.",
            "ACCESS_GIVEN",
            "Xóa phần quyền truy cập máy.",
        ),
    ],
)
def test_dialogue_to_durable_fact_and_agentops(
    flow,  # noqa: F811
    case,  # noqa: F811
    identity,  # noqa: F811
    topic,
    start,
    first,
    edit,
    second,
    drop,
):
    api, original, session, path = flow
    with case.db.owner.connect() as db:
        for number, codes in enumerate(SLOTS[topic]):
            for code in codes:
                db.execute(
                    "INSERT INTO app.context_code VALUES (%s,%s,%s,%s,'example')",
                    (case.release, topic, code, number),
                )
    conversation = Conversation(api, original["assessment_id"], session["session_id"], Index())
    assert conversation.path == path
    _, support = grant(case, identity, "SUPPORT")

    def snapshot():
        return valid(api.get(path), "ContextSnapshot")

    for revision, (text, code) in enumerate([(start, first), (edit, second), (drop, second)]):
        state = snapshot()
        preview = conversation.consider(text)
        assert preview and preview.code == code and preview.topic == topic
        assert preview.retract == (revision == 2)
        assert preview.previous == [None, first, second][revision]
        assert state == snapshot()
        with pytest.raises(ValueError):
            conversation.confirm(preview, approved=False)
        assert state == snapshot()
        saved = conversation.confirm(preview, approved=True)
        assert saved["revision"] == revision + 1
        assert saved["facts"] == (
            [] if preview.retract else [{"topic": topic, "code": code, "object_key": "A"}]
        )
        assert conversation.confirm(preview, approved=True) == saved
        assert snapshot() == saved
        assert api.get(path, headers=support).status_code in (403, 404)
    current = ok(api.get(READ + original["assessment_id"]))
    current.pop("session")
    assert original == current and case.stub.calls == ["B3"]
    with case.db.owner.connect() as db:
        rows = db.execute(
            "SELECT trace_id, data_redacted::text FROM app.trace_event ORDER BY occurred_at"
        ).fetchall()
        assert all(start not in raw and edit not in raw and drop not in raw for _, raw in rows)
        assert db.execute("SELECT count(*) FROM app.llm_reservation").fetchone() == (0,)
        trace = db.execute(
            "SELECT trace_id FROM app.trace_event WHERE stage='context_proposed' LIMIT 1"
        ).fetchone()[0]
    assert api.get(DETAIL + str(trace)).status_code == 403
    assert ok(api.get(DETAIL + str(trace), headers=support))["stages"]
    query = window(release=case.release, to=(datetime.now(UTC) + timedelta(microseconds=1)).isoformat())
    data = ok(api.get(ADMIN + "/agentops", headers=support, params=query))
    assert data["context"]["accepted"] == 3
    assert data["sent"] == 0
