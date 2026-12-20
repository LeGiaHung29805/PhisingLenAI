import csv
import json
from pathlib import Path
import runpy

import numpy as np
import pytest

from phisingml.training.b1_020 import canonical, encode, predict_b1
from phisingml.training.stage_020 import build
from phisingml.datasets.patch_020 import fingerprints
from phisinglenai.features.web import url_features


def test_b1_only_root():
    assert canonical("HTTPS://Example.org#section") == "https://example.org/"
    assert canonical("https://www.example.org:8443?q=A") == "https://www.example.org:8443/?q=A"
    assert canonical("http://example.org//a///b?x") == "http://example.org//a///b?x"
    assert canonical("https://bücher.de") == "https://xn--bcher-kva.de/"
    for root in ("https://example.org","http://example.org:81","https://[::1]"):
        for q in ("", "?param=A"):
            a,b = root+q,root+"/"+q
            assert canonical(a) == canonical(b) == canonical(canonical(a))
            x,n = encode([a,b])
            assert (x[0]!=x[1]).nnz == 0 and np.array_equal(n[0],n[1])
            assert url_features(a)[3] == 0 and url_features(b)[3] == 1
    with pytest.raises(ValueError):
        canonical("example.org")
    with pytest.raises(ValueError):
        predict_b1({},["https://example.org"])


def test_job_matches_inference(tmp_path):
    folder = tmp_path/"job"
    build(folder)
    job = runpy.run_path(str(folder/"train.py"))
    meta = json.loads((folder/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"]
    urls = ["https://one.example","http://two.example?a","https://three.example/a","http://unused.example"]
    x,a = encode(urls,original=True)
    xx,aa = encode(urls[:2])
    index = {k:i for i,k in enumerate(fingerprints(x[:2],a[:2]))}
    patched,n = job["apply_patch"](x,a,(index,xx,aa),np.array([True,True,True,False]))
    expected,nums = encode(urls[:3])
    assert (patched[:3]!=expected).nnz == 0
    np.testing.assert_array_equal(n[:3],nums)
    assert n[3,3] == 0
    with pytest.raises(AssertionError):
        job["apply_patch"](x,a,(index,xx,aa),np.ones(4,bool))


def test_packaged_job_dependencies(tmp_path):
    import builtins
    import symtable

    folder = tmp_path/"job"
    build(folder)
    tree = symtable.symtable((folder/"train.py").read_text(),"train.py","exec")
    known = set(tree.get_identifiers()) | set(dir(builtins))
    assert not {symbol.get_name() for fn in tree.get_children() for symbol in fn.get_symbols()
                if symbol.is_global() and symbol.get_name() not in known}


def test_inference_policy_and_output(monkeypatch):
    from phisingml.training import scale_011

    manifest = json.loads(Path("reports/root-020.json").read_bytes())
    extractor = json.loads(Path("reports/scale-011.json").read_bytes())["extractor"]

    def fake_margin(bundle, x, a):
        assert (x[::2] != x[1::2]).nnz == 0
        assert np.array_equal(a[::2], a[1::2])
        return np.tile([.2, .8], (len(a), 1))

    class Identity:
        def predict_proba(self, z):
            return z

    monkeypatch.setattr(scale_011,"margins",fake_margin)
    model = dict(policy=manifest["policy"],policy_sha=manifest["policy_sha"],extractor=extractor,
                 b1=None,logistic=Identity(),thresholds={"b1":.7})
    scores, flags = predict_b1(model, ["https://example.org","https://example.org/"])
    assert flags.all() and scores.tolist() == [.8,.8]


def test_020_evidence():
    folder = Path("reports/kaggle-020")
    cfg = json.loads((folder/"hyperparameters.json").read_bytes())
    baseline = json.loads(Path("reports/kaggle-016/hyperparameters.json").read_bytes())
    assert cfg["normalization"] == json.loads(Path("reports/root-020.json").read_bytes())
    assert cfg["pair_count"] == 10323 and cfg["pair_flips"] == 0
    assert cfg["thresholds"]["b3"] == baseline["thresholds"]["primary"]["b3"]
    for k in ("lock","svm","forest","tfidf","logistic","b3"):
        assert cfg[k] == baseline[k]
    with (folder/"metrics.csv").open() as f:
        rows = {(r["source"],r["model"]):r for r in csv.DictReader(f)}
    assert len(rows) == 7
    assert float(rows["validation","B1"]["fpr"]) < .015
    assert not rows["rmit","B1"]["fpr"]
    assert int(rows["uci","B1"]["n"]) == 179171
    for k, n in zip(("tp","fp","tn","fn"), (501,12,920,110)):
        assert float(rows["pilot","B3"][k]) == n
        assert float(rows["pilot","B3+B1"][k]) == n + float(rows["pilot","fallback"][k])
    with (folder/"strata.csv").open() as f:
        strata = list(csv.DictReader(f))
    for source in ("validation","pilot","uci","rmit"):
        splits = [r for r in strata if r["source"] == source and r["component"] == "combined"
                  and r["path"] != "all"]
        for k in ("tp","fp","tn","fn"):
            assert sum(float(r[k] or 0) for r in splits) == float(rows[source,"B1"][k] or 0)
