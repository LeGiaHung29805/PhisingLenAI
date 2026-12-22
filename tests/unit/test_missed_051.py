import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from phisinglenai.features import web
from phisinglenai.features.schema import NAMES
from phisingml.training.missed_051 import audit
from phisingml.training.stage_051 import build

ROOT = Path("reports/kaggle-051")


def test_evidence(tmp_path):
    out = tmp_path/"job"
    build(out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["kernel_sources"]
    code = (out/"persistent.py").read_text()
    assert "hold011" not in code and "pilot_validation(" not in code
    sha = json.loads((ROOT/"sha256.json").read_bytes())
    assert hashlib.sha256(code.replace("\n","\r\n").encode()).hexdigest()==sha["script"]
    for name,value in sha["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value
    assert any("DONE" in r["data"] for r in json.loads((ROOT/"kaggle-log.json").read_bytes()))
    hist = pd.read_csv(ROOT/"history.csv")
    assert len(hist)==25 and (hist.shap_error<1e-6).all() and (hist.platt_slope>0).all()


def test_replay():
    for name in ("splits.csv","folds.csv"):
        pd.testing.assert_frame_equal(pd.read_csv(ROOT/name),pd.read_csv(ROOT.parent/"kaggle-050"/name),atol=1e-10,rtol=0)
    m = pd.read_csv(ROOT/"misses.csv").set_index("seed")
    assert (m.b1+m.b3-m.both==m.either).all()
    b = pd.read_csv(ROOT/"b3.csv")
    t = b.query("part=='tune'")
    assert (1000*t.fp<15*(t.fp+t.tn)).all()
    np.testing.assert_array_equal(b.query("part=='held'").groupby("seed").fn.sum(),m.b3)
    c = pd.read_csv(ROOT/"cohorts.csv")
    assert (c.times*c.rows).sum()==m.both.sum()
    assert c.iloc[-1].matched==c.iloc[-1].groups


def test_schema_and_semantics():
    df = pd.read_csv(ROOT/"audit.csv")
    assert tuple(df.feature)==NAMES and (df.n==10787).all()
    a = audit(np.array([[0,0,3],[0,0,4]]),np.array([0,1]),["a","b","c"])
    assert a[1]["duplicate"]=="a" and a[2]["unique"]==2
    def values(html,url="https://example.org/"):
        return dict(zip(NAMES,web.extract(url,html)[-1],strict=True))
    assert values("<p>x</p>")["external_link_ratio"]==values('<a href="/a">A</a>')["external_link_ratio"]==0
    assert values('<a href="https://example.net/">A</a>')["external_link_ratio"]==1
    assert values("<p>x</p>","https://demo.github.io/")["is_free_hosting_platform"]==1
    assert values("<p>x</p>","https://bit.ly/x")["is_url_shortener"]==1
    assert values('<input autocomplete="cc-number">')["otp_pin_input_count"]==1
    assert values('<form><input type="password"></form><form action="https://example.net/"></form>')["has_cross_domain_form_action"]==1
