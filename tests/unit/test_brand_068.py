import hashlib
import json
from pathlib import Path

import pandas as pd
import pytest

from phisingml.datasets.prepare_068 import flags, web
from phisingml.training.stage_068 import build

ROOT = Path("reports/kaggle-068")
OLD = ROOT.parent/"kaggle-067"
COLS = ["n","tp","fp","tn","fn"]


@pytest.mark.parametrize("host,html,expected",[
    ("pay.example.org","<title>Example</title>",(False,False)),
    ("example.org","<title>pineapple</title>",(False,False)),
    ("login.apple.com","<title>Apple</title><h1>Apple</h1>",(False,False)),
    ("apple.example.org","<title>APPLE Apple</title>",(True,False)),
    ("example.org","<title>APPLE</title><h1>Microsoft</h1>",(True,False)),
    ("example.org","<title>Google</title><h1>Google</h1>",(True,True)),
    ("example.org","<img class=logo alt=Apple><footer>Apple</footer>",(False,True)),
    ("example.org","<img alt=Apple><footer>Apple</footer>",(False,False)),
])
def test_regions(host,html,expected):
    assert flags(host,web.LexborHTMLParser(html))==expected


def test_provenance(tmp_path):
    folder = tmp_path/"job"
    build(folder)
    meta = json.loads((folder/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    code = (folder/meta["code_file"]).read_text()
    assert "def decisions(" not in code and "hold011" not in code
    assert 'filters=[("split","=","train")]' in code
    sha = json.loads((ROOT/"sha256.json").read_bytes())
    assert hashlib.sha256(code.replace("\n","\r\n").encode()).hexdigest()==sha["script"]
    assert set(sha["files"])=={"brands068.json","coverage.csv","folds.csv","history.csv",
                               "hyperparameters.json","kaggle-log.json","metrics.csv","splits.csv"}
    for name,expected in sha["files"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected
    cfg = json.loads((ROOT/"hyperparameters.json").read_bytes())
    assert cfg["brands"]==json.loads((ROOT/"brands068.json").read_bytes())


def test_replay_and_cuts():
    s = pd.read_csv(ROOT/"splits.csv")
    old = pd.read_csv(OLD/"splits.csv").query("mode=='base'")
    pd.testing.assert_frame_equal(s,old[s.columns].reset_index(drop=True))
    f = pd.read_csv(ROOT/"folds.csv")
    locked = pd.read_csv(OLD/"folds.csv").query("cohort=='pilot'")
    key = ["seed","fold","route","threshold"]
    assert len(f)==len(f.merge(locked.query("mode=='base'")[key],validate="many_to_one"))==400
    q = "mode=='base' or (mode=='url' and route=='B3')"
    pd.testing.assert_frame_equal(f.query(q).sort_values(key+["mode"]).reset_index(drop=True),
                                  locked.query(q)[f.columns].sort_values(key+["mode"]).reset_index(drop=True))
    history = pd.read_csv(ROOT/"history.csv")
    assert len(history)==125 and history.groupby(["seed","fold","mode"]).size().eq(1).all()
    assert history.query("mode in ['url','base']")["columns"].eq(62).all()


def test_paired_counts():
    scores = pd.read_csv(ROOT/"metrics.csv")
    keys = ["seed","mode","route"]
    f = pd.read_csv(ROOT/"folds.csv")
    pd.testing.assert_frame_equal(f.groupby(keys)[COLS].sum(),
                                  scores.query("subset=='all'").set_index(keys)[COLS].sort_index())
    baseline = scores[scores["mode"]=="base"]
    paired = scores.merge(baseline,on=["seed","route","subset"],suffixes=("","_ref"),validate="many_to_one")
    assert len(paired)==len(scores)
    assert (paired.tp-paired.tp_ref==paired.rescued-paired.lost).all()
    assert (paired.fp-paired.fp_ref==paired.added-paired.fixed).all()
    assert paired.query("subset=='fallback'")[["rescued","lost","added","fixed"]].eq(0).all().all()
    coverage = pd.read_csv(ROOT/"coverage.csv").set_index("subset")
    assert coverage.loc["either","n"]+coverage.loc["neither","n"]==10787
    assert coverage.loc["all","n"]==10889
