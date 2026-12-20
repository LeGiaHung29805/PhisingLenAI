"""Freeze B1 confirmation without exposing any URL, HTML or test labels to Kaggle."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from phisingml.datasets import extract, import_sources as src
from phisingml.datasets.independent_validation import COHORT, remove_overlap
from phisingml.datasets.kaggle_lexical import export
from phisingml.datasets.split_groups import KEYS, check
from phisingml.training import b1_candidates as b1

NEW = tuple(f"train-{i:03}.parquet" for i in (10, 30, 50))


def prepare(args):
    raw, name, sha = args
    src.RAW = extract.RAW = raw
    src.fetch((name, sha))
    print(extract.process((name, sha)), flush=True)


def package(raw, out, owner):
    hashes = src.registry()
    previous = src.shards() + list(COHORT)
    if set(previous).intersection(NEW) or any(not n.startswith("train-") for n in NEW):
        raise ValueError("Unapproved confirmation shards")
    raw.mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        list(pool.map(prepare, [(raw, n, hashes[n]) for n in NEW]))
    for n in previous + list(NEW):
        meta = pq.ParquetFile(extract.CACHE/n).schema_arrow.metadata
        if meta[b"source_sha256"].decode() != hashes[n] or meta[b"revision"].decode() != src.REV:
            raise ValueError("Unexpected source "+n)
    prior = pd.concat([pd.read_parquet(extract.CACHE/n, columns=list(KEYS)) for n in previous],
                      ignore_index=True)
    blocks = []
    for n in NEW:
        df = pd.read_parquet(extract.CACHE/n)
        blocks.append(df.assign(shard=n, row_num=np.arange(len(df))))
    frame, counts = remove_overlap(pd.concat(blocks, ignore_index=True), prior)
    check(pd.concat([prior.assign(part="old", group_id=-1), frame.assign(part="new")]), "part")
    if set(frame.label) != {0, 1}:
        raise ValueError("Both classes required")
    b1.RAW = raw
    urls = b1.urls_from_shards(frame, hashes)
    out.mkdir(exist_ok=False)
    export(out, "confirm010", urls, frame.group_id, ["confirmation"]*len(frame), frame.label)
    np.save(out/"numeric010.npy", np.stack([v[:28] for v in frame.features]).astype("float32"))
    info = dict(revision=src.REV, shards={n: hashes[n] for n in NEW}, excluded=previous,
                counts=counts, groups=int(frame.group_id.nunique()), n=len(frame),
                positive=int(frame.label.sum()), split_hash=src.digest(out/"confirm010-keys.npz"),
                files={p.name: src.digest(p) for p in out.iterdir()})
    (out/"freeze010.json").write_text(json.dumps(info, indent=2))
    (out/"dataset-metadata.json").write_text(json.dumps(dict(
        id=owner+"/phisinglenai-confirm-010", title="PhisingLenAI Confirm 010",
        licenses=[{"name":"CC-BY-4.0"}],
        description="Static URL features and hashed counts, PhreshPhish authors https://huggingface.co/datasets/phreshphish/phreshphish. Group-disjoint training subset for confirmation.")))
    print(info)


if __name__ == "__main__":
    package(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
