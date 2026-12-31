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
