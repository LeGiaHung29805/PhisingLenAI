import pytest

from phisinglenai.api.errors import Failure
from phisinglenai.verification.choices import options, validate_option
from phisinglenai.verification.policy import WEIGHTS


@pytest.mark.parametrize("field", WEIGHTS)
def test_five_distinct_options_preserve_projection(field):
    items = options(field)
    assert len(items) == len({o["code"] for o in items}) == len({o["label"] for o in items}) == 5
    assert {o["answer"] for o in items} == {"YES", "NO", "UNKNOWN"}
    for o in items:
        assert o["code"].startswith(field + "_")
        validate_option(field, o["code"], o["answer"])
        with pytest.raises(Failure):
            validate_option(field, o["code"], "NO" if o["answer"] == "YES" else "YES")


def test_examples_follow_the_current_story_without_reinterpreting_a_choice():
    prompt = options("CTX_R02")
    updated = options("CTX_R02", [{"option_code": "CTX_R01_RUSH"}])
    assert "giục" in updated[0]["example"] and updated != prompt
    assert all(0 < len(o["example"]) <= 120 for key in WEIGHTS for o in options(key))
    for before, after in zip(prompt, updated, strict=True):
        assert all(before[field] == after[field] for field in ("code", "answer", "label"))
    assert options("CTX_R02", [{"option_code": None}]) == prompt
