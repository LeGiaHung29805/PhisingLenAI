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
