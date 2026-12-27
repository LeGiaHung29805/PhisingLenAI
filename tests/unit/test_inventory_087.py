from pathlib import Path
import json
from types import SimpleNamespace

import numpy as np
import pytest

from phisinglenai.features import web
from phisingml.datasets.features_087 import IDS, URL_IDS, measure
from phisingml.datasets.prepare_087 import bind87, snapshot
from phisingml.training.inventory_087 import profile87, overlap87


def test_b3_coordinates_and_missingness():
    for url in ("https://example.org", "https://a.example.org/path?foo=2#x", "http://例子.com/한글"):
        html = "<html><body><form><input type=password></form></body></html>"
        x = measure(url, html)
        assert tuple(x) == IDS and not {7,8,9}.intersection(x)
        b = web.extract(url,html)[-1]
        for key, col in [(11,0),(21,8),(28,5),(32,21),(35,17),(38,20),(48,30)]:
            assert x[key] == pytest.approx(b[col])
        assert tuple(measure(url)) == URL_IDS
        assert tuple(measure(url,"   ")) == URL_IDS


def test_url_units_and_different_definitions():
    url = "https://www.example.com:443/a.b/next?url=https://example.net/&preview&x=1.2"
    x = measure(url)
    assert [x[i] for i in range(15,28)] == [url.count(c) for c in "@,$; &.=%_-?:"]
    assert (x[6],x[28],x[31],x[32],x[33],x[37],x[42]) == (1,2,True,True,3,True,True)
    a = web.url_features(url)
    assert (a[7],a[11],a[22]) == (2,0,0)
    assert measure("https://example.com/abc?x=paypal")[5]
    assert measure("http://example.org/file.zip")[41]
    assert not measure("https://example.com/file.zip.html")[41]
    assert measure("http://127.0.0.1/path")[12]


def test_markup_resolution_and_no_execution():
    markup = """<html><title>Home</title><header>Other</header><footer>Example</footer>
    <a href="#">ok</a><a href="">empty</a><a href="/abc"></a><img src="/abc">
    <script src="//assets.example.org/lib.js"></script><img src="//other.net/app.apk">
    <div style="display: none"></div><button onclick="return false"></button>
    <form action="https://login.example.org/start"></form></html>"""
    x = measure("https://example.org/app", markup)
    assert [x[i] for i in range(48,57)] == [1,2,4,1,3,2,1,1,1]
    assert all(x[k] for k in (57,59,60,63,67,68,69,70))
    assert not any(x[k] for k in (58,62,64,65,66))
    x = measure("https://example.org/", '<a href="javascript:void(0)">link</a>')
    assert x[50] == x[51] == x[56] == 0 and x[53] == 1


def test_join_depends_on_capture_and_order():
    url, html = "https://example.org/path", "<html><h1>Test</h1></html>"
    _, url_hash, content_hash, _, b = web.extract(url,html)
    row = SimpleNamespace(snapshot_id="ok",url_hash=url_hash,content_hash=content_hash,coverage=62,features=b)
    record = dict(sha256="ok",url=url,html=html)
    assert len(snapshot(row, record)) == 67
    for key in ("sha256","url","html"):
        with pytest.raises(AssertionError):
            snapshot(row,dict(record,**{key:record[key]+"x"}))
    v = np.array([[1,0],[0,1]])
    assert bind87([1,2],[28,28],v,v) != bind87([1,2],[28,28],v,v[::-1])
    with pytest.raises(ValueError):
        bind87([1],[28,28],v,v)


def test_missing_rows_and_equality_on_common_subset():
    g = np.array([0,0,0,1,2])
    mask = np.ones(len(g),bool)
    values = np.array([1,1,1,0,np.nan])
    row = profile87(values,g,mask)
    assert (row["active_groups"],row["available"],row["rate"],row["dominant"]) == (1,4,.75,1.)
    assert profile87(values,g,~np.isfinite(values))["rate"] is None
    rows = overlap87(np.column_stack([values,values]),values[:,None],np.isfinite(values),[1,2])
    assert [(x["fid"],x["target"]) for x in rows]==[(1,"B0"),(2,"B0"),(2,"F1")]


def test_087_private_packaging(tmp_path):
    import ast
    import builtins
    import symtable
    from phisingml.training.stage_087 import build

    folder = tmp_path/"job"
    build(folder,"1"*40)
    raw = (folder/"audit.py").read_text(encoding="utf-8")
    meta = json.loads((folder/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    assert meta["kernel_sources"] == [] and len(meta["dataset_sources"]) == 5
    assert not any(any(bad in s for bad in ("comp","test","confirm","snapshots-086")) for s in meta["dataset_sources"])
    assert not any(isinstance(n,ast.Attribute) and n.attr.startswith("fit") for n in ast.walk(ast.parse(raw)))
    assert '"label"' not in raw and '"target"' not in raw
    table = symtable.symtable(raw,"audit.py","exec")
    def refs(scope):
        used = {s.get_name() for s in scope.get_symbols() if s.is_referenced() and s.is_global()}
        return used.union(*(refs(c) for c in scope.get_children()))
    defined = {s.get_name() for s in table.get_symbols() if s.is_assigned() or s.is_imported() or s.is_namespace()}
    assert not refs(table) - defined - set(dir(builtins))


def test_087_presence_and_private_pairs(tmp_path):
    from phisingml.training.pairs_087 import compare87, build
    a = np.array([0,1,1,0,1,1])
    b = np.array([-1,2,0,1,0,0])
    g = np.array([1,2,3,4,3,5])
    row, = compare87(a[:,None],[69],b[:,None],["B60"],g)
    assert row["only_f"] == 3 and row["only_f_groups"] == row["only_f_max"] == 2
    assert row["only_old"] == row["neither"] == row["both"] == 1 and row["equal"] == 0
    out = tmp_path/"pairs"
    build(out,"a"*40)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    assert len(meta["dataset_sources"]) == 8 and not meta["kernel_sources"]
    raw = (out/"audit.py").read_text(encoding="utf-8")
    assert 'pairs87(data, base, full, g)' in raw
    assert all(key not in raw for key in ('"label"', '"target"', 'snapshot086', '.fit('))


def test_087_reconcile_outputs_and_reject_reassigned_rows():
    from phisingml.training.leakage_guard import LeakageError
    from phisingml.training.report_087 import OUT, records, validate, verify_pairs, verify_profiles
    validate()
    pairs = records(OUT/"pairs.csv")
    pairs[0]["n"] = "10889"
    with pytest.raises(LeakageError, match="partition"):
        verify_pairs(pairs)
    profiles = records(OUT/"coverage.csv")
    next(x for x in profiles if x["fid"] == "70" and x["subset"] == "no_html")["available"] = "102"
    with pytest.raises(LeakageError):
        verify_profiles(profiles)
