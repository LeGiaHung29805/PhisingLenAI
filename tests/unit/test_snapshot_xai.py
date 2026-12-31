"""Independent additive game, measurement parity and redaction tests for M6."""
from itertools import permutations
from time import monotonic
from types import SimpleNamespace

import pytest

from phisinglenai.evidence import audit
from phisinglenai.evidence.snapshot import RATIOS, Snapshot
from phisinglenai.features.extractor import snapshot_features
from phisinglenai.features.schema import A, B, C

URL = "https://sub42.service-test.example.org:8080/Mã_A//go%20now?token=secret-marker&n=7"
HTML = """<html><head><title>Hồ sơ</title><link rel="icon"><meta http-equiv="refresh"></head>
<body><form method="POST" action="https://external.invalid/secret-marker">
<input name="user"><input type="Password" value="secret-marker"><input id="otp">
<input type="hidden"></form><form action="/internal"></form>
<a href="/local">terms</a><a href="//other.example/path">secret-marker</a>
<a href="#">Liên hệ</a><iframe style="display: none"></iframe>
<img src="data:image/png;base64,AB"><img src="//cdn.invalid/">
<script src="/private">window.location = 'secret-marker'</script>
<style>p {user-select: none}</style><p>Khẩn cấp 24h urgent</p></body></html>"""


@pytest.mark.parametrize("url,html", [
    ("https://apple.org/", '<title>Apple</title><h1>apple</h1><footer>apple</footer>'
     '<img id="logo" alt="Apple paypal"><link rel="icon" href="/logo">'),
    ("https://momo.shop.xyz/", '<title>Chính phủ</title><h1>mbbank</h1><footer>Google</footer>'),
    (URL, HTML), ("https://example.org", "<div></div>"),
    ("http://[2001:db8::1]:88/", '<form action=""><input type="password"></form>'),
    ("https://tên.example/ABC", '<title></title><title></title><a href=""/>'),
    ("http://127.0.0.1/", '<iframe height="0px"></iframe><form></form>'),
    ("https://bit.ly/a", '<a href="terms">privacy</a><script>urgent</script>'),
])
def test_measurements_match_frozen_extractor_and_redact(url, html):
    snapshot = Snapshot(url, html)
    values, reason = snapshot_features(url, html)
    assert not reason
    assert set(snapshot.url_readings) == set(A)
    names = A + B + C
    for feature in names:
        observed = snapshot.locate(feature)
        if observed is None:
            assert feature in RATIOS and values[feature] == 0
            continue
        assert observed.value == pytest.approx(values[feature], abs=1e-12), feature
        excerpt = observed.excerpt(feature)
        assert "secret-marker" not in excerpt + observed.locator
        assert audit._MEASUREMENT.fullmatch(excerpt) and audit._LOCATION.fullmatch(observed.locator)
    assert all(Snapshot(url, None).locate(key) is None for key in B + C)


def test_one_based_selector_numerator_denominator_and_absence():
    snapshot = Snapshot(URL, HTML)
    assert snapshot.locate("password_input_count").locator == "input[2]"
    assert snapshot.locate("otp_pin_input_count").locator == "input[3]"
    assert snapshot.locate("has_cross_domain_form_action").locator == "form[1].action"
    observed = snapshot.locate("external_link_ratio")
    assert observed.ratio == (1, 3) and observed.locator == "a[href][2]"
    assert observed.excerpt("external_link_ratio") == "external_link_ratio = 0.333333333333 (1/3)"
    assert Snapshot(URL, "<p/>").locate("external_link_ratio") is None
    assert Snapshot(URL, '<a href="/">a</a>').locate("external_link_ratio").ratio == (0, 1)
    assert Snapshot(URL, "<div/>").locate("password_input_count").value == 0


def test_threshold_is_strict_and_uses_independent_remainder():
    summary = dict(base_value=0, remainder=0, raw_output=0)
    audit.check_sum(summary, [.000999])
    with pytest.raises(audit.AdditivityError):
        audit.check_sum(summary, [.001])


@pytest.mark.parametrize("x,reference", [
    ([1., 1., 1.], [0., 0., 0.]),
    ([0., 0., 0.], [1., 1., 1.]),
    ([0., 1., 0.], [0., 1., 0.]),
    ([.5, 0., 1.], [1., 0., 0.]),
])
def test_exact_tree_values_against_every_feature_permutation(x, reference):
    np = pytest.importorskip("numpy")
    pytest.importorskip("sklearn")
    from phisinglenai.evidence.explain import tree_shap
    from phisinglenai.inference.b1 import NODE

    # Repeated split on column 0. Column 27 catches a too-narrow feature bitmask.
    columns = (0, 1, 27)
    nodes = np.array([
        (1, 2, 0, .5), (3, 4, 1, .5), (5, 6, 27, .5),
        (-1, -1, -1, .2), (-1, -1, -1, .8), (7, 8, 0, .75), (9, 10, 1, .5),
        (-1, -1, -1, .5), (-1, -1, -1, .6), (-1, -1, -1, .3), (-1, -1, -1, 1.),
        (-1, -1, -1, .1),
    ], dtype=NODE)
    model = SimpleNamespace(roots=np.array([0, 11]), nodes=nodes)

    def value(vector):
        i = 0
        while nodes[i]["feature"] >= 0:
            left, right, key, split = nodes[i]
            i = left if vector[key] <= split else right
        return (nodes[i]["value"] + .1) / 2

    sample = np.zeros(28)
    base = np.zeros(28)
    sample[list(columns)], base[list(columns)] = x, reference
    expected = np.zeros(28)
    for order in permutations(columns):
        row = base.copy()
        for i in order:
            previous = value(row)
            row[i] = sample[i]
            expected[i] += (value(row) - previous) / 6
    actual = tree_shap(model, sample, base, monotonic() + 1)
    np.testing.assert_allclose(actual, expected, atol=1e-14, rtol=0)
    with pytest.raises(TimeoutError):
        tree_shap(model, sample, base, monotonic() - 1)


def test_rank_uses_original_order_for_ties_and_actual_sum_of_omitted_terms():
    np = pytest.importorskip("numpy")
    pytest.importorskip("sklearn")
    from phisinglenai.evidence.explain import Decomposition

    values = Decomposition(A[:8], np.array([1., -1., 2., 5., -4., 0., .2, -.4]), .3, 99., .4)
    indices = values.ranked()
    assert indices == [3, 4, 2, 0, 1]
    summary, _ = values.audit(indices)
    assert summary["remainder"] == pytest.approx(-.2)
    with pytest.raises(audit.AdditivityError):
        audit.check_sum(summary, values.terms[indices])
    values.terms[0] = np.nan
    with pytest.raises(ValueError):
        values.ranked()
