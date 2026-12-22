import pytest
import numpy as np

from phisingml.datasets.dom_059 import NAMES, extract
from phisingml.training.coverage_059 import audit


def values(html):
    return dict(zip(NAMES,extract("https://shop.example.org/start",html),strict=True))


@pytest.mark.parametrize(("html","kind","n","ratio"),[
    ("<p>Hi</p>","no_anchor",0,0),
    ('<a></a><a href="#top"></a><a href="mailto:test@example.com"></a>',"no_usable_target",0,0),
    ('<a href="javascript:void(0)"></a><a href="data:text/plain,hello"></a>',"no_usable_target",0,0),
    ('<a href="/contact"></a><a href="//www.example.org/"></a>',"internal_only",2,1),
    ('<a href="/ok"></a><a href="https://example.net"></a>',"has_external",2,.5),
    ('<base href="https://example.net/"><a href="next"></a>',"has_external",1,0),
])
def test_navigation(html,kind,n,ratio):
    v = values(html)
    assert sum(v[key] for key in NAMES[:4])==v[kind]==1
    assert v["usable_links"]==n and v["internal_ratio"]==ratio


def test_form_ownership():
    v = values('<form id="safe"><input type=password></form>'
               '<form id="other" action="https://example.net/"><input type=text></form>')
    assert v["password_form"] and v["sensitive_action_absent"]
    assert not v["sensitive_action_external"]
    v = values('<form id="x" action="http://example.net/login"></form>'
               '<form><input form="x" type="password"></form><input form="x" autocomplete="one-time-code">')
    assert v["password_otp_same_form"] and v["sensitive_action_external"] and v["sensitive_action_downgrade"]
    assert not v["sensitive_action_absent"]


def test_separate_and_unbound_inputs():
    v = values('<form action=""><input type=password></form>'
               '<form action="javascript:void(0)"><input name="otp"></form>'
               '<input form="missing" autocomplete="cc-number">')
    assert v["sensitive_action_empty"] and v["sensitive_action_unknown"] and v["sensitive_orphan"]
    assert v["otp_form"] and not v["password_otp_same_form"] and not v["card_form"]
    v = values('<form><input autocomplete="cc-number"><input type=hidden name="otp">'
               '<input disabled type=password></form>')
    assert v["card_form"] and not v["otp_form"] and not v["password_form"]
    assert not values('<form><input type=password name="otp"></form>')["password_otp_same_form"]


def test_override_and_base():
    v = values('<base href="https://example.net/"><form id="f" action="local">'
               '<input type=password></form><button form="f" formaction="http://example.net/x">OK</button>')
    assert v["sensitive_action_external"] and not v["sensitive_action_downgrade"]
    assert v["sensitive_override_external"] and v["sensitive_override_downgrade"]
    assert not values('<base href="https://example.net/"><form><input type=password></form>')["sensitive_action_external"]
    with pytest.raises(ValueError):
        values("")


def test_missing_html_is_not_a_negative_feature():
    y = np.tile([0,1],4)
    full = np.arange(8)!=0
    x = np.array([extract("https://example.org","<p>Hi</p>")]*7)
    data = audit(y,np.arange(8),np.repeat(np.arange(4),2),full,np.zeros((7,62)),x,NAMES)
    assert data["coverage"][0]["missing"]==1
    assert data["features"][0]["active_rate"]==1
    assert sum(r["available"] for r in data["features"] if r["cell"]>=0 and r["label"]>=0 and r["feature"]=="no_anchor")==7
