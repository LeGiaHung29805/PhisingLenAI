"""Off-network counterfactual checks for the post-trial local proposal."""

import pytest

from phisinglenai.agents.revision_scope import ScopedProposal
from phisinglenai.agents.vn_scope81.evidence import Index


@pytest.fixture(scope="module")
def index():
    return Index()


I = ("Tôi đầu tư trực tuyến, ngân hàng đã ghi có.", "Họ yêu cầu nộp thêm phí.")
J = ("Tôi ứng tuyển việc online, tôi đã ứng một phần.", "Họ đổi tài khoản nhận cọc.")
R = ("Tôi nhờ lấy lại tiền, tôi đã chuyển phí hỗ trợ.", "Tôi chưa cho họ điều khiển điện thoại.")


def setup_agent(index, lines):
    agent = ScopedProposal(index)
    for line in lines:
        agent.ingest(line)
    assert len(agent.respond()["facts"]) == 2
    return agent


@pytest.mark.parametrize(
    "lines,subject,other,expected",
    [
        (I, "tiền về tài khoản", "khoản thu phí", "FEE_EXTRA"),
        (I, "cách tính phí", "tiền về tài khoản", "CREDITED"),
        (J, "khoản tiền ứng", "người nhận cọc", "CHANGED"),
        (J, "người nhận tiền", "việc ứng tiền", "PART_PAID"),
        (R, "tiền công hỗ trợ", "quyền truy cập máy", "ACCESS_DENIED"),
        (R, "quyền điều khiển", "phần tiền công", "FEE_SENT"),
    ],
)
@pytest.mark.parametrize(
    "template",
    [
        "Mình xóa phần {subject}, đừng bỏ cả hai nhé.",
        "Không tính lời tôi vừa khai về {subject}, còn {other} thì cứ giữ lại.",
        "Giữ lại {other}, không tính lời tôi nói về {subject}.",
        "minh xin rut phan {subject} con {other} thi cu giu lai",
    ],
)
def test_only_named_subject_is_removed(index, lines, subject, other, expected, template):
    a = setup_agent(index, lines)
    for _ in range(2):
        a.ingest(template.format(subject=subject, other=other))
        out = a.respond()
        assert out["mode"] == "RETRACT" and out["facts"] == [expected]
        assert {p["code"] for p in out["review"]} == {expected}
    a.ingest("Nhắc lại giúp mình các bước đi.")
    assert a.respond()["facts"] == [expected]


@pytest.mark.parametrize(
    "template",
    [
        "Đừng xóa phần tiền cọc, cũng đừng bỏ cả hai.",
        "Chị ấy kể không tính lời chị ấy nói về khoản ứng.",
        "Nếu tôi xóa phần người nhận, đừng bỏ cả hai nhé.",
        "Giả sử người tuyển bảo tôi rút lại thông tin cọc.",
        "Tôi không muốn bỏ phần cọc.",
        "Tôi có nên xóa phần người nhận hay không?",
    ],
)
def test_denied_edit_keeps_both(index, template):
    a = setup_agent(index, J)
    a.ingest(template)
    assert a.respond()["facts"] == ["CHANGED", "PART_PAID"]


@pytest.mark.parametrize(
    "lines,change,wanted",
    [
        (J, "Tôi xin đính chính, tôi chưa nộp cọc, bỏ lời cũ về phần này.", ["CHANGED", "UNPAID"]),
        (I, "Đính chính, phí bị trừ vào tiền rút, thay cho ý cũ.", ["CREDITED", "FEE_DEDUCT"]),
        (
            R,
            "Tôi nhầm, tôi đã cho họ thao tác trên máy, bỏ lời cũ về phần này.",
            ["ACCESS_GIVEN", "FEE_SENT"],
        ),
    ],
)
def test_replacement_is_not_a_removal(index, lines, change, wanted):
    a = setup_agent(index, lines)
    a.ingest(change)
    assert a.respond()["facts"] == wanted
    assert a.respond()["calls"] == 0


def test_distinct_channels(index):
    a = setup_agent(index, I)
    assert a.topic == "INVEST"
    b = setup_agent(index, J)
    assert b.topic == "JOB"
    b.ingest("Đính chính, tôi đã đóng đủ tiền cọc.")
    assert b.respond()["mode"] == "CLARIFY" and b.respond()["facts"] == []
    assert a.respond()["facts"] == ["CREDITED", "FEE_EXTRA"]


@pytest.mark.parametrize("form", ["y chang", "Y CHANG", "giống như"])
def test_equality_phrase_precedes_negation_expansion(index, form):
    a = setup_agent(index, J)
    a.ingest(f"Tôi xin đính chính, chỗ nhận tiền cọc {form} hôm đầu.")
    assert a.respond()["facts"] == ["PART_PAID", "SAME"]


def test_case_continuity_is_not_a_payment(index):
    a = setup_agent(index, J)
    a.ingest("Vẫn là chuyện soát vé, tôi chưa nói sang vụ nào khác.")
    assert not a.pending
    assert a.respond()["facts"] == ["CHANGED", "PART_PAID"]


def test_real_negation_remains_negative(index):
    a = setup_agent(index, J)
    a.ingest("Tôi đính chính, tôi chẳng chuyển tiền cọc.")
    assert a.respond()["facts"] == ["CHANGED", "UNPAID"]
