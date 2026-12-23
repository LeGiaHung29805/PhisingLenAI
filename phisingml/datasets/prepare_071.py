"""Recover only the 070 external train rows, without reading any held-out labels."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import hashlib

from .prepare_070 import index, signature, digest, REV, REPO, NEW, CACHE, KEYS, components
from .prepare_065 import skeleton, web
from phisinglenai.features.schema import HTML_LIMIT


def selection(root):
    lock = json.loads(Path("reports/scale-011.json").read_bytes())
    assert digest(root/"split011.npz")==lock["hashes"]["split011.npz"]
    split = np.load(root/"split011.npz",allow_pickle=False)
    train = np.flatnonzero(split["splits"]=="train")
    pilot = index()
    frames,offsets = [],{}
    start = 0
    for i in range(56):
        name = f"train-{i:03}.parquet"
        path = (CACHE.parent/"scale011-keys" if name in NEW else CACHE)/name
        meta = pq.read_metadata(path).metadata
        assert meta.get(b"sha",meta.get(b"source_sha256")).decode()==lock["shards"][name]
        rows = pd.read_parquet(path,columns=list(KEYS))
        offsets[name] = start
        start += len(rows)
        rows["shard"] = name
        rows["row_num"] = np.arange(len(rows))
        frames.append(rows)
    df = pd.concat(frames,ignore_index=True)
    df["group"] = components(df)
    pos = (pilot.shard.map(offsets)+pilot.row_num).to_numpy(dtype=int)
    bridge = df.group.to_numpy()[pos]
    ix = train[~np.isin(split["groups"][train],bridge)]
    ref = pd.read_csv("reports/kaggle-070/fits.csv").query("study=='transfer' and level=='full'").iloc[0]
    assert len(ix)==77243 and hashlib.sha256(ix.astype("<i8").tobytes()).hexdigest()==ref.sha256
    g = split["groups"][ix]
    valid = df[df.group.isin(g)&df.shard.isin(NEW)&df.url_hash.ne("")].copy()
    for key in ("snapshot_id","url_hash","content_hash"):
        valid = valid[~(valid[key].ne("")&valid.duplicated(key))]
    counts = pd.Series(g).value_counts()
    ok = valid.groupby("group").size().reindex(counts.index).eq(counts)
    valid = valid[valid.group.isin(ok[ok].index)].copy()
    order = pd.Series(np.arange(len(g)),index=g).groupby(level=0).min()
    valid["order"] = valid.group.map(order)+valid.groupby("group").cumcount()
    valid = valid.sort_values("order")
    assert np.array_equal(g[valid.order],valid.group)
    valid["label"] = split["labels"][ix][valid.order.to_numpy()]
    assert not valid.group.isin(bridge).any()
    print("eligible",len(valid),valid.label.sum(),flush=True)
    print(valid.groupby("shard").label.agg(["size","sum"]).to_string(),flush=True)
    valid.to_parquet(root/"selected.parquet",index=False)


if __name__=="__main__":
    selection(Path(sys.argv[1]))
