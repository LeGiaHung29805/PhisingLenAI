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
