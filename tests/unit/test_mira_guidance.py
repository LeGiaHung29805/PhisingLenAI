from decimal import Decimal

from phisinglenai.verification.guidance import guidance
from phisinglenai.verification.policy import Fact


def test_low_weight_release_uses_only_confirmed_structured_replies():
    p1 = Decimal(".51")
    urgent = dict(context_code="CTX_R01", option_code="CTX_R01_RUSH", answer="YES")
    stranger = dict(context_code="CTX_R02", option_code="CTX_R02_STRANGER", answer="YES")
    assert guidance(p1, {}, [urgent], [])["level"] == "MEDIUM"
    combined = guidance(p1, {}, [urgent, stranger], [])
    assert combined["level"] == "HIGH" and combined["raised"]
    assert "người lạ" in combined["reasons"][0]
    for choice in ("NO", "UNKNOWN"):
        assert guidance(p1, {}, [dict(urgent, answer=choice, option_code=None)], []) is None
    assert guidance(p1, {"CTX_R03": Fact("CTX_R03", 1, "YES", False)}, [], []) is None


def test_independent_objects_and_action_floor():
    paid = dict(topic="JOB", object_key="A", code="PART_PAID")
    changed = dict(topic="JOB", object_key="B", code="CHANGED")
    assert guidance(.51, {}, [], [paid, changed])["level"] == "HIGH"
    assert guidance(.51, {}, [], [paid, dict(changed, object_key="A")])["level"] == "CRITICAL"
    assert not guidance(.87, {}, [], [paid])["raised"]
    access = dict(topic="RECOVERY", object_key="A", code="ACCESS_GIVEN")
    assert guidance(.51, {}, [], [access])["level"] == "CRITICAL"
    assert guidance(.51, {}, [], [dict(access, code="ACCESS_DENIED")]) is None


def test_role_of_caller_and_request_change_the_precaution_not_the_score():
    from phisinglenai.verification.safety import contextual, GUIDES

    read = dict(context_code="CTX_R03", option_code="CTX_R03_READ", answer="YES")
    sent = dict(read, option_code="CTX_R03_SEND")
    page = dict(read, option_code="CTX_R03_PAGE", answer="UNKNOWN")
    bank = dict(context_code="CTX_R04", option_code="CTX_R04_BANK", answer="YES")
    assert guidance(.51, {}, [page, bank], []) is None
    assert contextual([page, bank], []) == GUIDES["page"]
    assert contextual([bank], []) == GUIDES["bank"]
    assert contextual([], []) is None
    for answer, key in ((read, "otp"), (sent, "send")):
        result = guidance(.51, {}, [answer], [])
        assert result["level"] == "HIGH"
        assert result["safety"] == GUIDES[key]._asdict()
        assert result["actions"][0] == GUIDES[key].now
        assert result["safety"]["condition"].startswith("Nếu")


def test_device_takeover_and_payments_come_before_requests():
    paid = dict(topic="JOB", object_key="A", code="PART_PAID")
    access = dict(topic="RECOVERY", object_key="B", code="ACCESS_GIVEN")
    alert = dict(context_code="CTX_R06", option_code="CTX_R06_LINK", answer="YES")
    for rows in ([paid, access], [access, paid]):
        result = guidance(.51, {}, [alert], rows)
        assert result["level"] == "CRITICAL"
        assert "Ngắt kết nối" in result["safety"]["now"]
        assert "cọc" in result["actions"][1]
        assert "cài" in result["actions"][2]


def test_initial_plan_prefers_observations_and_never_uses_unlinked_rule():
    from phisinglenai.verification.safety import initial, initial_view, GUIDES

    item = dict(p1={"level": "MEDIUM"}, labels=[dict(id="T07", state="SUSPECTED")],
                rule_hits=["PASSWORD_FIELD"], rule_evidence={})
    assert initial(item) == GUIDES["qr"]
    assert "Nếu có mã QR" in initial_view(item)["possibility"]
    item["rule_evidence"]["PASSWORD_FIELD"] = ["E01"]
    assert initial(item) == GUIDES["password"]
    item["p1"]["level"] = "LOW"
    assert initial(item) == GUIDES["low"]
    assert "possibility" not in initial_view(item)
    assert all(all(v and len(v) <= 500 for v in g) for g in GUIDES.values())
