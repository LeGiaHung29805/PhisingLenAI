from dataclasses import replace
from math import exp
from pathlib import Path
import struct

import pytest

from phisinglenai.api.settings import Settings
from phisinglenai.features.schema import A, NAMES
from phisinglenai.inference.bundle import (
    Counts, RESEARCH_016, WEIGHT_FILE, digest, load,
)
from phisinglenai.inference.registry import Registry
from tests.model_factory import make

pytest.importorskip("sklearn")
pytest.importorskip("catboost")


@pytest.mark.parametrize("mode", ["B1", "B3"])
def test_calibrated_numeric_and_missing_masks(tmp_path, mode):
    model = load(tmp_path, make(tmp_path, mode), "replay")
    names = A if mode == "B1" else NAMES
    values = dict.fromkeys(names, 0.)
    url = "https://example.org/"
    if mode == "B1":
        # One lexical coordinate, class 1 probability .2, logistic intercept -1.
        assert model.score(url, values) == pytest.approx(1 / (1 + exp(.1)))
        assert model.score(url + "?query=2#test", values) == model.score(url, values)
        values[names[0]] = 30
        assert model.score(url, values) == pytest.approx(1 / (1 + exp(-1.25)))
    else:
        assert model.score(url, values) == pytest.approx(1 / (1 + exp(1.7)))
        values[names[0]] = 20
        assert model.score(url, values) == pytest.approx(1 / (1 + exp(-1.3)))
    for invalid in [dict(reversed(values.items())), dict.fromkeys(names[:-1], 0.),
                    values | {names[0]: float("nan")}, values | {names[-1]: float("inf")}]:
        with pytest.raises(ValueError):
            model.score(url, invalid)


@pytest.mark.parametrize("field", ["artifact_uri", "artifact_hash", "mode", "calibration", "schema",
                                   "extractor", "bundle"])
def test_all_db_pins_required_even_after_warmup(tmp_path, field):
    identity = make(tmp_path, "B1")
    registry = Registry(tmp_path, "test")
    assert registry.resolve(identity) is registry.resolve(identity)
    bad = {"artifact_uri": "../file", "mode": "B3", "bundle": "../escape"}.get(field, "d" * 64)
    with pytest.raises((ValueError, OSError)):
        registry.resolve(replace(identity, **{field: bad}))


@pytest.mark.parametrize("override", [
    dict(schema_sha256="3" * 64), dict(extractor_sha256="4" * 64), dict(runtime={}),
    dict(features=list(reversed(A))), dict(preprocessing="unknown"), dict(weights_sha256="0" * 64),
    dict(calibration=dict(kind="platt", slope=1., intercept=0.)), dict(threshold=1.1),
    dict(status="RELEASE"), dict(source_revision=""), dict(extra="x"),
])
def test_reject_incompatible_manifests_even_with_matching_digest(tmp_path, override):
    with pytest.raises(ValueError):
        load(tmp_path, make(tmp_path, "B1", **override), "test")


def test_duplicate_keys_and_corrupted_weights(tmp_path):
    entry = make(tmp_path, "B1")
    path = tmp_path / entry.artifact_uri
    original = path.read_bytes()
    path.write_bytes(b'{"mode":"B1",' + original[1:])
    with pytest.raises(ValueError):
        load(tmp_path, replace(entry, artifact_hash=digest(path.read_bytes())), "replay")
    path.write_bytes(original)
    weights = path.parent / WEIGHT_FILE["B1"]
    registry = Registry(tmp_path, "replay")
    registry.resolve(entry)
    weights.write_bytes(b"broken")
    with pytest.raises(ValueError):
        registry.resolve(entry)


def test_wrong_catboost_shape(tmp_path):
    with pytest.raises(ValueError):
        load(tmp_path, make(tmp_path, "B3", width=28), "test")


def test_forest_dimensions_cycles_and_trailing_bytes():
    from phisinglenai.inference.b1 import B1, HEADER, NODE, TREES
    from tests.model_factory import forest
    data = forest()
    offset = len(data) - TREES * 3 * NODE.itemsize
    for invalid in (data[:-1], data + b"!", HEADER.pack(b"PLA1", 2**31, 1),
                    data[:offset] + struct.pack("<i", 0) + data[offset + 4:]):
        with pytest.raises(ValueError):
            B1.load(invalid)


def test_no_research_serving_or_rounded_gate(tmp_path):
    entry = make(tmp_path, "B1")
    for env in ("demo", "staging", "local", "production"):
        with pytest.raises(ValueError):
            load(tmp_path, entry, env)
    counts = dict(tp=80, fn=20, fp=1, tn=50)
    assert Counts(**counts).passed()
    for invalid in [dict(tp=79), dict(tn=49), dict(tp=0, fn=0), dict(tn=0, fp=0)]:
        assert not Counts(**(counts | invalid)).passed()
    proof = dict(report_sha256="a"*64, split_sha256="b"*64, independent_groups=True,
                 international=counts, vietnam=counts, routed_international=counts, routed_vietnam=counts)
    for changes in ({"vietnam": counts | {"tn": 49}}, {"split_sha256": "c"*64}):
        bad = make(tmp_path, "B1", status="RELEASE", confirmation=proof | changes)
        with pytest.raises(ValueError):
            load(tmp_path, bad, "production")
    for changes in ({"source_sha256": RESEARCH_016["B1"]}, {"run_id": "016"}):
        bad = make(tmp_path, "B1", status="RELEASE", confirmation=proof, **changes)
        with pytest.raises(ValueError):
            load(tmp_path, bad, "production")
    good = make(tmp_path, "B1", status="RELEASE", confirmation=proof)
    assert load(tmp_path, good, "production").manifest.confirmation.passed()


def test_private_root_settings(tmp_path):
    for path in [".", Path.cwd(), tmp_path, tmp_path / "html" / "models"]:
        with pytest.raises(ValueError):
            Settings.load({"MODEL_BUNDLE_ROOT": str(path), "SNAPSHOT_ROOT": str(tmp_path / "html")})
    root = str(tmp_path / "models")
    assert Settings.load({"MODEL_BUNDLE_ROOT": root}).model_root == root


def test_linked_weights_are_rejected(tmp_path):
    identity = make(tmp_path, "B1")
    weights = tmp_path / identity.bundle / WEIGHT_FILE["B1"]
    (tmp_path / "linked").hardlink_to(weights)
    with pytest.raises(ValueError):
        load(tmp_path, identity, "replay")


def test_vectorizer_ignores_query_and_fragment():
    from phisinglenai.inference.b1 import counts
    base = counts("https://Example.org/path")
    assert not (base != counts("https://example.org/path?token=test#fragment")).nnz
    assert (base != counts("https://example.org/other")).nnz

def test_b1_reference_is_read_only_model_scoped_and_matches_original_margin(tmp_path):
    from phisinglenai.inference.b1 import counts

    entry = make(tmp_path, "B1")
    model = load(tmp_path, entry, "replay").model
    reference, svm, forest, terms = model.reference
    assert (svm, forest) == model.margins(counts("https://example.org/"), reference)
    assert model.reference is model.reference
    assert not reference.flags.writeable and not terms.flags.writeable
    assert load(tmp_path, entry, "replay").model.reference is not model.reference
    row = counts("https://fixture.example/second")
    x = reference + 1
    assert model.components(row, x)[0] == model.margins(row, x)[0]
