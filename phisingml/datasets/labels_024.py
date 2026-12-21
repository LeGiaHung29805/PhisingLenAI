"""Cross-check original development labels from pinned train columns. No holdout labels."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess
import sys
from phisingml.training.b1_020 import encode
from phisingml.datasets.patch_020 import fingerprints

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
    assert meta.num_row_groups==1 and meta.schema.names[:3]==["sha256","url","label"]
    label = meta.row_group(0).column(2)
    stop = (label.dictionary_page_offset or label.data_page_offset)+label.total_compressed_size
    payload = part(f"0-{stop-1}")
    assert len(payload)==stop
    return pq.ParquetFile(io.BytesIO(payload),metadata=meta).read(columns=["url","label","sha256"])


def selection(root):
    lock = json.loads(Path("reports/scale-011.json").read_bytes())
    assert src.digest(root/"split011.npz") == lock["hashes"]["split011.npz"]
    keys = np.load(root/"split011.npz")
    allowed = np.unique(keys["groups"][np.isin(keys["splits"],["train"])])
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
    frame["group"] = components(frame)
    frame = frame[frame["group"].isin(allowed)]
    fresh = frame[frame.shard.isin(NEW)]
    source = Path("data/splits/434367634ddb/pilot")
    meta = json.loads((source/"manifest.json").read_bytes())
    assert src.digest(source/"samples.parquet")==meta["checksums"]["samples.parquet"]
    pilot = pd.read_parquet(source/"samples.parquet",columns=["shard","row_num","url_hash"],
                            filters=[("split","==","train")])
    retained = frame.merge(pilot,on=["shard","row_num","url_hash"],validate="one_to_one")
    return pd.concat([fresh,retained],ignore_index=True)


def package(root):
    frame = selection(root)
    def process(item):
        name, subset = item
        file = root/(name+".npz")
        if file.exists():
            return file
        table = column(name)
        urls,labels,groups = [],[],[]
        for row in subset.itertuples():
            if not row.url_hash:
                continue
            i = int(row.row_num)
            assert table["sha256"][i].as_py()==row.snapshot_id
            u = normalize(table["url"][i].as_py())[0]
            assert sha256(u.encode()).hexdigest()==row.url_hash
            y = {"benign":0,"phish":1}.get(table["label"][i].as_py())
            if y is not None:
                urls.append(u)
                labels.append(y)
                groups.append(row.group)
        x,a = encode(urls)
        np.savez_compressed(file,keys=np.asarray(list(fingerprints(x,a)),dtype="S64"),
                            groups=np.asarray(groups),labels=np.asarray(labels))
        print(name,len(labels),flush=True)
        return file
    with ThreadPoolExecutor(6) as pool:
        jobs = [pool.submit(process,item) for item in frame.groupby("shard")]
    files = [j.result() for j in jobs]
    out = root/"audit"
    out.mkdir(exist_ok=True)
    data = {k:np.concatenate([np.load(f)[k] for f in files]) for k in ("keys","groups","labels")}
    dest = out/"source024.npz"
    np.savez_compressed(dest,**data)
    manifest = dict(sha256=src.digest(dest),rows=len(data["keys"]),shards=len(files),revision=src.REV)
    print(manifest)
    Path("reports/source-024.json").write_text(json.dumps(manifest,indent=2)+"\n")
    (out/"dataset-metadata.json").write_text(json.dumps(dict(
        id="thomastedison/phisinglenai-audit-labels-024",title="PhisingLenAI Audit Labels 024",
        licenses=[{"name":"CC-BY-4.0"}],description="PhreshPhish authors, HF phreshphish/phreshphish. Derived training group IDs, feature fingerprints and original binary label codes for consistency checks.")))


if __name__ == "__main__":
    package(Path(sys.argv[1]))
