import csv
import json
from pathlib import Path
import runpy

import pandas as pd

from phisingml.training.stage_037 import build

ROOT = Path("reports/kaggle-037")


def rows(name):
    with (ROOT/(name+".csv")).open(encoding="utf8") as file:
        return list(csv.DictReader(file))


def test_separation(tmp_path):
    out = tmp_path/"job"
    build(out)
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    all_refs = set()
    for role in ("development","reserve","exclude"):
        for row in rows(role):
            assert row["ref"] not in all_refs and row["role"]==role and row["approved"]=="0"
            assert (row["ref"] in meta["dataset_sources"])==(role=="development")
            all_refs.add(row["ref"])
    assert len(all_refs)==19 and len(meta["dataset_sources"])==7
    assert meta["dataset_sources"][-1]=="thomastedison/phisinglenai-audit-labels-024"


def test_static(tmp_path):
    out = tmp_path/"job"
    build(out)
    job = runpy.run_path(str(out/"audit.py"))
    assert job["parsed"]("https://EXAMPLE.org#x")==("https://example.org/","example.org")
    assert job["parsed"]("example.org")==("","")
    df = pd.DataFrame({"domain":["example.vn","test.vn"]})
    result = job["screen"]("ltngphqu",df)
    assert result.label.eq("unlabelled").all() and result.url.eq("").all()
    assert result.host.tolist()==df.domain.tolist()


def test_outputs():
    summary = pd.read_csv(ROOT/"screen.csv").set_index("owner")
    by = pd.read_csv(ROOT/"by_label.csv")
    files = pd.read_csv(ROOT/"files.csv")
    overlap = pd.read_csv(ROOT/"overlap.csv")
    owners = {r["ref"].split("/")[0] for r in rows("development")}
    assert owners==set(summary.index)==set(files.owner)==set(by.owner)
    assert files.sha256.str.fullmatch("[a-f0-9]{64}").all() and len(files)==16
    assert (summary.valid==summary.distinct+summary.duplicates).all()
    assert (summary.hits024+summary.skipped<=summary.distinct).all()
    for key in ("rows","valid","vn"):
        assert by.groupby("owner")[key].sum().equals(summary[key].sort_index())
    assert len(overlap)==15 and (overlap.opposite<=overlap.urls).all()
    assert len({frozenset([r.left,r.right]) for r in overlap.itertuples()})==15
    assert set(by[by.owner.isin(["ltngphqu","daddychillonkaggle"])].label)=={"unlabelled"}
    assert summary.loc["ltngphqu","valid"]==0
    assert by.query("owner=='pak3k8' and label=='benign_url'").valid.sum()==0


def test_020_contract(tmp_path,monkeypatch):
    from phisingml.training.b1_020 import encode
    from phisingml.datasets.patch_020 import fingerprints
    import numpy as np

    out = tmp_path/"job"
    build(out)
    job = runpy.run_path(str(out/"audit.py"))
    monkeypatch.setitem(job["domain"].__globals__,"registered",lambda h:"example.org")
    urls = ["https://example.org","http://www.example.org/a?b=3"]
    values = [job["parsed"](u)[0] for u in urls]
    x,a = encode(urls)
    num = np.asarray([job["url_features"](u) for u in values],dtype=np.float32)
    assert np.array_equal(num,a)
    assert list(job["fingerprints"](x,num))==list(fingerprints(x,a))
