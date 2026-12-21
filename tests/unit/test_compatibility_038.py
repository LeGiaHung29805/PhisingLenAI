import csv
import hashlib
import json
from pathlib import Path
import runpy

from phisingml.training.stage_038 import build

ROOT = Path("reports/kaggle-038")


def rows(file):
    with (ROOT/(file+".csv")).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def test_contract(tmp_path):
    folder = tmp_path/"job"
    build(folder)
    meta = json.loads((folder/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    assert len(meta["dataset_sources"])==6 and not any("confirm" in v or "test" in v for v in meta["dataset_sources"])
    job = runpy.run_path(str(folder/"audit.py"))
    result = json.loads((ROOT/"audit.json").read_bytes())
    assert result["verified"]==job["HASHES"] and len(job["HASHES"])==13
    assert result["content_rows_read"]==0 and result["content_metadata_only"]==job["CONTENT"]
    assert {r["access"] for r in job["CONTENT"]}=={"restricted"}
    assert result["common_lex"]==0
    assert hashlib.sha256((folder/"audit.py").read_bytes().replace(b"\r\n",b"\n")).hexdigest()==json.loads(
        (ROOT/"sha256.json").read_bytes())["script_lf"]


def test_schema_coverage():
    from phisinglenai.features.schema import NAMES
    matrix = rows("compatibility")
    assert len(matrix)==65 and tuple(r["feature"] for r in matrix[:62])==NAMES
    assert [int(r["PhishVN_v4_index_0"]) for r in matrix if r["PhishVN_v4_index_0"]]==list(range(27))
    assert len(rows("content_crosswalk"))==54
    profiles = rows("profiles")
    for part in rows("splits"):
        group = [r for r in profiles if (r["source"],r["split"])==(part["source"],part["split"])]
        names = {"vn":NAMES[:21]+NAMES[22:28],"intl":NAMES,"scale020":NAMES[:28]}[part["source"]]
        assert tuple(r["feature"] for r in group)==names
        assert int(part["n"])==int(part["positive"])+int(part["negative"])
        assert all(r["finite"]==(part["complete"] if i>=28 else part["n"]) for i,r in enumerate(group))
        if part["split"]=="train" and part["source"]!="intl":
            slices = [r for r in rows("train_slices") if r["source"]==part["source"]]
            assert sum(int(r["empty"]) for r in slices)==int(part["empty_path"])
            for r in slices:
                assert int(r["n"])==sum(int(r[k]) for k in ("empty","slash","other"))
                assert r["n"]==part["positive" if r["label"]=="1" else "negative"]
