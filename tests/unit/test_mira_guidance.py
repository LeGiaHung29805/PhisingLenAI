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
