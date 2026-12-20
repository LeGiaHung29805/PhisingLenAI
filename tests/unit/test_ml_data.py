import json
from pathlib import Path

import pytest

pytest.importorskip("tldextract")
import pandas as pd
from phisinglenai.features.extractor import snapshot_features
from phisinglenai.features.schema import A, B, C, NAMES, HTML_LIMIT
from phisinglenai.features.web import extract, domain
from phisingml.datasets.split_groups import components, check


def test_schema():
    ref = next(Path("docs/specs/v4.1").glob("*Explorer*")).read_text(encoding="utf8")
    schema = json.JSONDecoder().raw_decode(ref.split("features=", 1)[1])[0]
    assert tuple(x[1] for x in schema) == NAMES
    assert (len(A),len(B),len(C)) == (28,24,10)


def test_features_and_parity():
    url = "https://a.example.com.vn/login?q=123"
    html = """<html><title>Paypal</title><form method="POST" action="https://other.test">
        <input type=password><input name=otp></form><script>window.location='/'</script></html>"""
    features, error = snapshot_features(url, html)
    assert error is None
    assert list(features.values()) == extract(url,html)[-1]
    assert extract(url,html)[:4] == extract(url,html,identity_only=True)[:4]
    for key in ("has_cross_domain_form_action","password_input_count","otp_pin_input_count",
                "post_form_count","has_inline_js_redirect","brand_claim_conflict_score"):
        assert features[key] == 1
    assert domain("a.example.com.vn")[0]=="example.com.vn"
    assert snapshot_features("http://127.0.0.1/")[0]["has_raw_ip_host"] == 1
    assert snapshot_features("https://tên.vn")[0]["is_punycode_xn"] == 1
    assert snapshot_features(url,None)[1]=="HTML_MISSING"
    assert snapshot_features(url,"X"*(HTML_LIMIT+1))[1]=="HTML_TOO_LARGE"
    with pytest.raises(ValueError):
        snapshot_features("invalid")


def test_transitive_leakage():
    df = pd.DataFrame(dict(domain=["a","a","b","c"], cluster=["","k","k",""],
        snapshot_id=list("1234"),url_hash=list("1234"),content_hash=[""]*4,
        split=["train","train","test","test"]))
    df["group_id"] = components(df)
    assert list(df.group_id)==[0,0,0,3]
    with pytest.raises(ValueError,match="Leakage"):
        check(df)
    df.loc[2,"split"]="train"
    check(df)
