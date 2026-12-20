"""Derive PhishVN train/val features while retaining the original split assignments."""
import csv
import io
import json
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from phisinglenai.features.web import url_features
from phisingml.datasets import import_sources as src
from phisingml.datasets.extract import CACHE
from phisingml.datasets.kaggle_lexical import export
from phisingml.datasets.kaggle_vn import URL, development, group_folds
from phisingml.datasets.scale_extract import NEW
from phisingml.training.vietnam_development import ARCHIVE_SHA, neutral_url, SCHEME_INDEX


def original_schemes(path):
    result = {}
    with ZipFile(path) as z, z.open("data/dataset_url.csv") as f:
        for row in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")):
            if row["split"] not in ("train", "val") or row["tier"] not in ("gold", "silver"):
                continue
            if row["is_llm"].lower() in ("true", "1"):
                continue
            try:
                url, _ = neutral_url(row["url"])
            except ValueError:
                continue
            scheme = row["url"].strip().lower().partition("://")
            result.setdefault(url, set()).add(scheme[0] if scheme[1] else "missing")
    return {k:next(iter(v)) if len(v)==1 else "mixed" for k,v in result.items()}


def package(out):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"source.zip"
        src.download(URL, path)
        frame, excluded, _ = development(path, Path("artifacts/runs/baseline-20261220T104943Z"))
        schemes = original_schemes(path)
    pool = np.flatnonzero(frame.part.eq("train"))
    frame["split"] = frame.part.replace({"val":"challenge"})
    for tag, ix in zip(("calibration","operating"), group_folds(frame.iloc[pool])[:2]):
        frame.loc[pool[ix], "split"] = tag
    if len(frame) != 13876:
        raise ValueError("Unexpected pilot")
    hashes = src.registry()
    seen = set()
    for name in src.shards(True):
        fresh = name in NEW
        folder = CACHE.parent/"scale011-keys" if fresh else CACHE
        table = pq.read_table(folder/name, columns=["domain"])
        if table.schema.metadata[b"sha" if fresh else b"source_sha256"].decode()!=hashes[name]:
            raise ValueError(name)
        seen.update(table.column("domain").to_pylist())
    collision = frame.group.isin(seen)
    frame = frame[~collision].reset_index(drop=True)
    assert frame.groupby("group").split.nunique().max() == 1
    frame["scheme"] = frame.url.map(schemes)
    assert frame.scheme.notna().all()
    stats = frame.groupby(["split","label","scheme"]).size().reset_index(name="n")
    print(stats, flush=True)
    out.mkdir(exist_ok=False)
    export(out, "vn012", frame.url, frame.groupby("group").ngroup(), frame.split, frame.label)
    http = np.asarray([url_features(u) for u in frame.url], dtype="float32")
    https = np.asarray([url_features("https"+u[4:]) for u in frame.url], dtype="float32")
    np.savez_compressed(out/"schemes012.npz", http=http, https=https, scheme=frame.scheme.to_numpy(dtype=str))
    report = dict(source="10.17632/b97hxbxtpd.4", revision=ARCHIVE_SHA, reference=src.REV,
                  old_exclusions=excluded, extra_excluded=int(collision.sum()), groups=frame.group.nunique(),
                  counts=stats.to_dict("records"), scheme_column=SCHEME_INDEX,
                  hashes={p.name:src.digest(p) for p in out.iterdir()})
    Path("reports/vn-012.json").write_text(json.dumps(report, indent=2)+"\n")
    (out/"dataset-metadata.json").write_text(json.dumps(dict(
        id="thomastedison/phisinglenai-vn-012", title="PhisingLenAI VN 012",
        licenses=[{"name":"CC-BY-4.0"}], description="Thai Nguyen Vu, PhishVN v4 https://doi.org/10.17632/b97hxbxtpd.4. Credit NCSC Tin Nhiem Mang, ChongLuaDao and Tranco. Derived train and val feature matrices, domain filtered.")))


if __name__ == "__main__":
    package(Path(sys.argv[1]))
