"""Recover development root URLs only from pinned train columns. No holdout labels."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlsplit

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from phisingml.datasets import import_sources as src
from phisingml.datasets.extract import CACHE
from phisingml.datasets.scale_extract import NEW
from phisingml.datasets.split_groups import KEYS, components
from phisinglenai.features.web import normalize


def column(name):
    if not name.startswith("train-") or name not in src.shards(True):
        raise ValueError("Only train shards allowed")
    url = f"https://huggingface.co/datasets/{src.REPO}/resolve/{src.REV}/data/{name}"

    def part(span):
        return subprocess.check_output(["curl.exe" if sys.platform=="win32" else "curl",
            "-fsSL","--retry","6","--retry-all-errors","--max-time","45","--max-filesize","8000000",
            "--range",span,url],stderr=subprocess.DEVNULL)

    meta = pq.read_metadata(io.BytesIO(part("-65536")))
    buf = io.BytesIO()
    for i in range(meta.num_row_groups):
        c = meta.row_group(i).column(meta.schema.names.index("url"))
        start = c.dictionary_page_offset or c.data_page_offset
        stop = start+c.total_compressed_size
        assert stop < 8000000
        payload = part(f"{start}-{stop-1}")
        assert len(payload) == stop-start
        buf.seek(start)
        buf.write(payload)
    buf.seek(0)
    return pq.ParquetFile(buf,metadata=meta).read(columns=["url"])["url"]


def selection(root):
    lock = json.loads(Path("reports/scale-011.json").read_bytes())
    assert src.digest(root/"split011.npz") == lock["hashes"]["split011.npz"]
    keys = np.load(root/"split011.npz")
    allowed = np.unique(keys["groups"][np.isin(keys["splits"],["train","calibration","validation"])])
    assert not np.intersect1d(allowed,keys["groups"][keys["splits"]=="confirmation"]).size
    blocks = []
    for name in src.shards(True):
        path = (CACHE.parent/"scale011-keys" if name in NEW else CACHE)/name
        meta = pq.ParquetFile(path).schema_arrow.metadata
        assert meta.get(b"sha",meta.get(b"source_sha256")).decode() == lock["shards"][name]
        block = pd.read_parquet(path,columns=list(KEYS))
        block["shard"] = name
        block["row_num"] = np.arange(len(block))
        blocks.append(block)
    frame = pd.concat(blocks,ignore_index=True)
    fresh = frame[frame.shard.isin(NEW) & np.isin(components(frame),allowed)]
    source = Path("data/splits/434367634ddb/pilot")
    meta = json.loads((source/"manifest.json").read_bytes())
    assert src.digest(source/"samples.parquet") == meta["checksums"]["samples.parquet"]
    pilot = pd.read_parquet(source/"samples.parquet",columns=["shard","row_num","url_hash","split"],
                            filters=[("split","in",["train","validation"])])
    return pd.concat([fresh,pilot],ignore_index=True)


def recover(root):
    frame = selection(root)
    def process(item):
        name, subset = item
        file = root/(name+".roots")
        if file.exists():
            return
        urls = column(name)
        out = []
        for i,h in zip(subset.row_num,subset.url_hash):
            if not h:
                continue
            u = normalize(urls[int(i)].as_py())[0]
            assert sha256(u.encode()).hexdigest() == h
            if not urlsplit(u).path:
                out.append(u)
        file.write_text(json.dumps(out))
        print(name,len(out),flush=True)
    with ThreadPoolExecutor(5) as pool:
        jobs = [pool.submit(process, item) for item in frame.groupby("shard")]
    for job in jobs:
        job.result()


if __name__ == "__main__":
    recover(Path(sys.argv[1]))
