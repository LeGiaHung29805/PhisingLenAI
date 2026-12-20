"""Audit development sources and export only external B1 matrices."""
import csv
import io
import json
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from phisinglenai.features.web import domain, normalize, url_features
from phisingml.datasets.extract import CACHE
from phisingml.datasets.import_sources import digest
from phisingml.datasets.kaggle_lexical import export
from phisingml.training.vietnam_development import neutral_url

HASHES = {
    "phishvn.zip": "308351e9d0c0fca13a81f2f63524a7dee08ccba6c775848d125b3da5525d0ab5",
    "rmit.xlsx": "1c2ced98e251eddcb7128a744da2da3cd922ec6a8b0beb6f63ae10b9b390221d",
    "uci.zip": "0a639fd03aea6308c5b1c10c92aa23c2ce1505447a9137271865cd0badc9a59a",
}


def phresh(lock):
    domains, urls = set(), set()
    counts = Counter()
    for name, expected in lock["shards"].items():
        file = CACHE/name
        if not file.is_file():
            file = CACHE.parent/"scale011-keys"/name
        meta = pq.ParquetFile(file).schema_arrow.metadata
        assert meta.get(b"sha", meta.get(b"source_sha256")).decode() == expected
        # Only existing duplicate keys, never rows from the raw benchmark.
        keys = pq.read_table(file, columns=["domain", "url_hash"])
        domains.update(keys["domain"].to_pylist())
        urls.update(keys["url_hash"].to_pylist())
        counts[name.split("-")[0]+"_keys"] += len(keys)
    c = lock["counts"]
    total = sum(s["n"] for s in lock["summary"].values())
    assert counts == {"train_keys":498255, "test_keys":168060}
    assert total + sum(c[k] for k in ("reserved","overlap","invalid","duplicates_or_conflicts")) == counts["train_keys"]
    return domains, urls, dict(counts, partitions=lock["summary"], exclusions=c)


def phishvn(path):
    counts, seen = Counter(), set()
    with ZipFile(path) as z:
        for part in ("train","val"):
            with z.open("data/splits/url_"+part+".csv") as f:
                for row in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")):
                    assert row["split"] == part
                    url = row["url"].strip()
                    scheme = "present" if url.lower().startswith(("http://","https://")) else "absent"
                    counts["/".join([part,row["tier"],row["label"],scheme])] += 1
                    try:
                        seen.add(neutral_url(url)[1])
                    except ValueError:
                        continue
    assert sum(counts.values()) == 44175
    return seen, dict(counts)


def rmit(path):
    with ZipFile(path) as z:
        strings = ["".join(s.itertext()) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        rows = ET.fromstring(z.read("xl/worksheets/sheet1.xml")).findall(".//{*}row")
        assert strings[int(rows[0].find("{*}c[@r='D1']/{*}v").text)] == "Phishing Website"
        assert len(rows) == 608
        for row in rows[1:]:
            cell = row.find("{*}c[@r='D"+row.get("r")+"']")
            assert cell.get("t") == "s"
            yield strings[int(cell.findtext("{*}v"))].replace("[.]", "."), 1


def uci(path):
    with ZipFile(path) as z, z.open("PhiUSIIL_Phishing_URL_Dataset.csv") as f:
        for row in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")):
            yield row["URL"], {"1":0, "0":1}[row["label"]]


def filter_rows(source, domains, hashes, vn, prior):
    stats = Counter()
    candidates, conflicts, all_domains = {}, set(), set()
    for raw, label in source:
        stats["raw_"+str(label)] += 1
        if not raw.strip().lower().startswith(("http://","https://")):
            stats["missing_protocol"] += 1
            continue
        try:
            url, host = normalize(raw)
            group = domain(host)[0]
        except (ValueError, UnicodeError):
            stats["invalid"] += 1
            continue
        all_domains.add(group)
        if group in domains or sha256(url.encode()).hexdigest() in hashes:
            stats["phresh"] += 1
        elif group in vn:
            stats["phishvn_dev"] += 1
        elif group in prior:
            stats["prior_external"] += 1
        elif url in candidates:
            if candidates[url][1] != label:
                conflicts.add(url)
            stats["duplicate"] += 1
        else:
            candidates[url] = (group,label)
    stats["conflicting_keys"] = len(conflicts)
    frame = pd.DataFrame([(u,g,y) for u,(g,y) in candidates.items() if u not in conflicts],
                         columns=["url","group","label"])
    assert len(frame) and not set(frame.group).intersection(domains | vn | prior)
    stats.update(kept_0=int((frame.label==0).sum()),kept_1=int(frame.label.sum()),
                 groups=int(frame.group.nunique()))
    return frame, dict(stats), all_domains


def package(root, out):
    assert all(digest(root/name) == sha for name,sha in HASHES.items())
    lock = json.loads(Path("reports/scale-011.json").read_bytes())
    assert digest(Path("src/phisinglenai/features/web.py")) == lock["extractor"]
    domains, hashes, counts = phresh(lock)
    vn, buckets = phishvn(root/"phishvn.zip")
    info = dict(inputs=HASHES, phresh=counts, phishvn=buckets, extractor=lock["extractor"],
                phishvn_dev_domains=len(vn), phresh_domains=len(domains-{""}), external={})
    for file in ("vietnam_hard_negatives.json", "vietnam_hard_negatives_extra.json"):
        vn.update(neutral_url(row["url"])[1] for row in json.loads((Path("phisingml/datasets")/file).read_bytes()))
    out.mkdir(exist_ok=False)
    prior = set()
    for tag, rows in [("rmit",rmit(root/"rmit.xlsx")), ("uci",uci(root/"uci.zip"))]:
        df, stats, seen = filter_rows(rows,domains,hashes,vn,prior)
        print(tag, stats, flush=True)
        if tag == "uci":
            assert stats["raw_1"] == 100945 and stats["raw_0"] == 134850
        prior.update(seen)
        info["external"][tag] = stats
        export(out,tag+"017",df.url,df.groupby("group").ngroup(),["external"]*len(df),df.label)
        numeric = np.array([url_features(u) for u in df.url], dtype="float32")
        assert numeric.shape == (len(df),28) and np.isfinite(numeric).all()
        np.save(out/(tag+"017.npy"),numeric)
    info["hashes"] = {p.name:digest(p) for p in sorted(out.iterdir())}
    Path("reports/audit-017.json").write_text(json.dumps(info,indent=2)+"\n")
    (out/"dataset-metadata.json").write_text(json.dumps(dict(
        id="thomastedison/phisinglenai-external-017",title="PhisingLenAI External 017",
        licenses=[{"name":"CC-BY-4.0"}], description="Derived URL feature matrices only. Joshua Dwight, RMIT Vietnam E-Commerce 2022–2024 (10.25439/rmt.32644527.v1). Arvind Prasad and Shalini Chandra, PhiUSIIL (UCI dataset 967). Filtered domains and duplicate URLs. Static research use.")))


if __name__ == "__main__":
    package(Path(sys.argv[1]),Path(sys.argv[2]))
