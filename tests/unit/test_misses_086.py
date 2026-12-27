from hashlib import sha256
from types import SimpleNamespace

import numpy as np
import pytest

from phisingml.datasets.prepare_086 import verify_source
from phisingml.datasets.snapshot_086 import NAMES, inspect_html
from phisingml.training.leakage_guard import LeakageError
from phisingml.training.misses_086 import (
    align86, frequency86, indicators86, mixed86, select86,
)

URL = "https://www.example.com/dashboard"


def flags(body, target=None):
    bits = inspect_html(URL, "<html>"+body+"</html>", target)
    return {name for name, bit in zip(NAMES, bits, strict=True) if bit}


def test_snapshot_label_and_html_chain():
    html = "<html>ok</html>"
    digest = lambda s: sha256(s.encode()).hexdigest()
    row = SimpleNamespace(snapshot_id="sample", date="2025", lang=None,
                          url_hash=digest(URL), content_hash=digest(html),
                          coverage=62, features=[0]*28 + [len(html)])
    source = dict(sha256="sample", date="2025", lang=None, url=URL, html=html, label="phish")
    assert verify_source(row, source) == 1
    assert verify_source(row, dict(source, label="benign")) == 0
    for k in ("sha256", "date", "lang", "html"):
        with pytest.raises(AssertionError):
            verify_source(row, dict(source, **{k: "changed"}))
    with pytest.raises(KeyError):
        verify_source(row, dict(source, label="unresolved"))


def test_identity_fields_require_their_own_form_and_static_override():
    result = flags('<form action="https://example.org"><input disabled type=password></form>'
                   '<form id="f" action="/signin"></form><input form="f" type=email>')
    assert {"request_internal", "identity_only"} <= result
    assert "request_external" not in result
    assert "input_sensitive" not in result
    result = flags('<form id="f"><input autocomplete="username"></form>'
                   '<button form="f" formaction="//another.net" onclick="return false"></button>')
    assert {"request_event", "request_override", "request_external",
            "request_external_only_identity", "request_absent_empty"} <= result
    assert "no_submit_destination" not in result


def test_no_execution_or_guessing_missing_destination():
    result = flags('<script>document.write("placeholder")</script><form onsubmit="return false">'
                   '<input type=password></form><input form="unknown" type=email>')
    assert {"body_empty", "thin_script", "request_absent_empty", "no_submit_destination",
            "request_event", "request_no_form", "input_sensitive"} <= result
    assert not {"identity_only", "request_internal", "request_external"} & result
    invalid = flags('<form action="javascript:void(0)"><input type=password></form>')
    assert {"request_unresolved", "no_submit_destination"} <= invalid
    assert "request_internal" not in invalid
    outside = flags('<base href="https://another.net/"><form action="/send"><input type=email></form>')
    assert "request_external" in outside


def test_label_metadata_cannot_change_features():
    body = "<title>EXAMPLE</title><h1>example</h1><script>other</script>"
    with_target, without = flags(body, "example"), flags(body)
    assert {"target_host", "target_text", "target_heading", "target_on_page"} <= with_target
    assert {x for x in with_target if not x.startswith("target_")} == without
    assert "target_on_page" not in flags(body, "other")
    assert "target_on_page" not in flags(body, "exam")
    assert "target_known" not in flags(body, "unknown")
    assert "challenge_hint" in flags("<title>Just a moment</title>")
    assert "error_hint" in flags("<p>Page not found</p>")


def test_all_five_voters_and_strict_margin_exclude_shared_groups():
    y = np.array([1, 1, 1, 1, 1, 1, 0, 0])
    groups = np.array([0, 1, 2, 3, 0, 5, 0, 7])
    cell = np.array([13, 13, 13, 8, 12, 12, 13, 13])
    full = np.ones(len(y), dtype=bool)
    score = np.zeros((5, len(y)))
    score[:, 4:6] = .8
    limits = np.full_like(score, .4)
    limits[1, 1] = .1
    votes = {k: (score >= limits) for k in ("B1", "B3", "W50")}
    votes["B3"][4, 2] = True
    arms, _ = select86(y, full, cell, votes, score, limits, groups)
    assert {k: list(np.flatnonzero(v)) for k,v in arms.items()} == {"miss":[0], "caught":[5], "benign":[7]}
    votes["W50"][0, 0] = True
    with pytest.raises(LeakageError):
        select86(y, full, cell, votes, score, limits, groups)


def test_distinguish_template_conflicts_from_repeat_counts():
    row = mixed86("key", np.array([2,2,4,4,6]), np.array([1,1,1,0,0]),
                  np.array([True,True,True,False,False]))
    assert row["target_conflicts"] == 1 and row["target_repeated"] == 3
    assert row["mixed_rows"] == 2 and row["mixed"] == 1


def test_matching_weights_and_small_unsupported_strata():
    codes = np.array([0,0,0,0,1,1,1,1,2,2,2,2])
    arms = {k: codes == i for i, k in enumerate(["miss", "caught", "benign"])}
    strata = np.array([72,72,73,74,72,73,73,74,72,73,73,73])
    groups = np.arange(12)
    groups[0] = groups[1]
    weights, support = align86(arms, strata, groups, 1)
    assert [r["supported"] for r in support] == [1,1,0]
    assert np.allclose(weights["caught"][4:8], [2,.5,.5,0])
    outcomes = np.array([1,1,0,0,1,0,0,0,0,0,0,0])
    row, ctrl, _ = frequency86({"example":{"flag":outcomes}}, arms, weights, groups)
    assert row["equal_group_rate"] == pytest.approx(1/3)
    assert ctrl["rate"] == .25 and ctrl["standardized"] == pytest.approx(2/3)
    missing, _ = align86(arms, strata, groups)
    assert frequency86({"example":{"flag":outcomes}}, arms, missing, groups)[0]["standardized"] is None
    groups[4] = groups[0]
    with pytest.raises(LeakageError):
        align86(arms, strata, groups)


def test_feature_indices_and_disjoint_snapshot_categories():
    x = np.zeros((4,62))
    x[0,40], x[1,42], x[2,43], x[3,44] = 1,1,1,1
    f = {key: np.zeros(4) for key in NAMES}
    f["error_hint"][0] = f["body_short"][0] = f["body_short"][1] = 1
    f["identity_only"][2] = f["input_identity"][2] = 1
    b = indicators86(x, f, {"usable_links":np.zeros(4)}, {"login":np.zeros(4), "sensitive":np.zeros(4)})
    assert [np.flatnonzero(b["B3"][k]).item() for k in ("iframe", "meta_refresh", "inline_redirect", "missing_title")] == list(range(4))
    assert [int(arr.sum()) for arr in b["BUCKET"].values()] == [1,1,0,1,1]
    assert not any(k.startswith("target_") for k in b["STATIC086"])
    assert b["JOINT"]["request_without_b3_password_otp"].sum() == 1


def test_086_offline_package_uses_only_verified_dependencies(tmp_path):
    import ast
    import builtins
    from hashlib import sha256
    import json
    from pathlib import Path
    import symtable
    from phisingml.datasets import prepare_086, snapshot_086
    from phisingml.training.stage_086 import build, pinned

    # A packaging fixture without any dataset contents, never submitted.
    manifest = tmp_path/"fixture.json"
    meta = pinned("059", "dom059.json")
    meta.update(names=snapshot_086.NAMES, rows=10889, full=10787, source="thomastedison/phisinglenai-snapshots-086",
                sha256="0"*64, extractor=sha256(Path(snapshot_086.__file__).read_bytes()).hexdigest(),
                packager=sha256(Path(prepare_086.__file__).read_bytes()).hexdigest())
    manifest.write_text(json.dumps(meta))
    folder = tmp_path/"audit"
    build(folder, "0"*40, manifest)
    code = (folder/"audit.py").read_text(encoding="utf-8")
    table = symtable.symtable(code, "audit.py", "exec")

    def globals_used(scope):
        refs = {s.get_name() for s in scope.get_symbols() if s.is_referenced() and s.is_global()}
        return refs.union(*(globals_used(child) for child in scope.get_children()))

    known = {s.get_name() for s in table.get_symbols() if s.is_assigned() or s.is_imported() or s.is_namespace()}
    assert not globals_used(table) - known - set(dir(builtins))
    assert not any(isinstance(n, ast.Attribute) and n.attr.startswith("fit") for n in ast.walk(ast.parse(code)))
    assert "verify_cut(" in code and "check_split(" in code and "inspect86(" in code
    meta = json.loads((folder/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    assert not any(any(s in name for s in ("compphish", "test", "confirm", "scale-011"))
                   for name in meta["dataset_sources"])
    assert meta["kernel_sources"] == ["thomastedison/phisinglenai-root-nested-083"]


def test_kaggle_086_aggregate_evidence(monkeypatch):
    from phisingml.training import report_086

    monkeypatch.setattr(report_086.sys, "argv", ["report_086", "--check"])
    report_086.main()
