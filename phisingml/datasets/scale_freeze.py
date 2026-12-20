"""Freeze the B1 scale study using the connected components of all source keys."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.sparse import save_npz
from sklearn.feature_extraction.text import HashingVectorizer

from phisinglenai.features.web import normalize, url_features
from phisingml.datasets.scale_extract import NEW, ROOT, src
from phisingml.datasets.extract import CACHE
from phisingml.datasets.split_groups import KEYS, check, components
from phisingml.training.b1_candidates import url_text
from phisingml.training.train_baselines import load


def source_rows():
    hashes = src.registry()
    meta, dev, _ = load(Path("data/splits/434367634ddb/pilot"))
    if meta["checksums"]["splits.csv"] != "080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44":
        raise ValueError("Wrong pilot")
    blocks = []
    for name in src.shards(True):
        fresh = name in NEW
        path = (ROOT if fresh else CACHE)/name
        attrs = pq.ParquetFile(path).schema_arrow.metadata
        if attrs[b"sha" if fresh else b"source_sha256"].decode() != hashes[name]:
            raise ValueError("Wrong source "+name)
        if not fresh and attrs[b"revision"].decode() != src.REV:
            raise ValueError("Wrong revision")
        block = pd.read_parquet(path, columns=None if fresh else list(KEYS))
        block["shard"] = name
        block["row_num"] = np.arange(len(block))
        block["pilot"] = -1
        block["origin"] = "fresh" if fresh else "protected"
        if not fresh:
            block["label"] = -1
            block["url"] = ""
            train = dev[(dev.shard == name) & (dev.split == "train")]
            if len(train):
                idx = train.row_num.to_numpy(dtype=int)
                assert np.array_equal(block.snapshot_id.iloc[idx], train.snapshot_id)
                block.loc[idx, "pilot"] = train.index.to_numpy()
                block.loc[idx, "origin"] = "pilot"
                block.loc[idx, "label"] = train.label.to_numpy(dtype=int)
        blocks.append(block)
    return pd.concat(blocks, ignore_index=True), dev


def isolate(df):
    df["group_id"] = components(df)
    protected = df.origin.eq("protected")
    blocked = df.group_id.isin(df.group_id[protected])
    pilot_groups = df.group_id[df.origin.eq("pilot")]
    candidate = df[~blocked].copy()
    candidate["fit_only"] = candidate.group_id.isin(pilot_groups)
    valid = candidate.label.isin([0, 1]) & (candidate.url.ne("") | candidate.pilot.ge(0))
    clean = candidate[valid].copy()
    clean = clean.sort_values("pilot", ascending=False, kind="stable")
    for key in ("snapshot_id", "url_hash", "content_hash"):
        labels = clean[clean[key].ne("")].groupby(key).label.nunique()
        clean = clean[~clean[key].isin(labels[labels > 1].index)]
    for key in ("snapshot_id", "url_hash", "content_hash"):
        clean = clean[~(clean[key].ne("") & clean.duplicated(key))]
    author = df.shard.str.startswith("test-")
    counts = dict(source_train=int((~author).sum()), author_keys=int(author.sum()),
                  reserved=int((protected & ~author).sum()), overlap=int((blocked & ~protected).sum()),
                  invalid=int((~valid).sum()), duplicates_or_conflicts=int(valid.sum()-len(clean)))
    assert not set(clean.group_id).intersection(df.group_id[protected])
    return clean, counts


def partition(clean, sizes=(8000, 4000, 3000)):
    rng = np.random.default_rng(42)
    eligible = clean.loc[~clean.fit_only, "group_id"].unique()
    order = rng.permutation(eligible)
    counts = clean.groupby("group_id").size()
    clean["split"] = "train"
    for split, minimum in zip(("confirmation", "validation", "calibration"), sizes):
        end = np.searchsorted(counts.loc[order].cumsum(), minimum)+1
        if end > len(order):
            raise ValueError("Not enough independent groups for "+split)
        clean.loc[clean.group_id.isin(order[:end]), "split"] = split
        order = order[end:]
    check(clean)
    if len(clean.split.unique()) != 4 or clean.groupby("split").label.nunique().min() != 2:
        raise ValueError("Each partition needs both classes")
    order = rng.permutation(clean.loc[clean.split.eq("train"), "group_id"].unique())
    clean["rank"] = clean.group_id.map(pd.Series(np.arange(len(order)), index=order)).fillna(len(order))
    return clean.sort_values("rank", kind="stable").reset_index(drop=True)


def package(out):
    df, dev = source_rows()
    clean, counts = isolate(df)
    del df
    frame = partition(clean)
    print(counts, frame.groupby(["split","label"]).size(), flush=True)
    out.mkdir(exist_ok=False)
    hold = frame.split.eq("confirmation").to_numpy()
    labels = frame.label.to_numpy(dtype=int).copy()
    np.save(out/"hold011.npy", labels[hold])
    labels[hold] = -1
    np.savez_compressed(out/"split011.npz", groups=frame.group_id.to_numpy(dtype=int),
                        splits=frame.split.to_numpy(dtype=str), labels=labels,
                        pilot=frame.pilot.to_numpy(dtype=int))
    fresh = frame[frame.pilot.lt(0)]
    vectorizer = HashingVectorizer(analyzer="char", ngram_range=(2, 5), n_features=2**21,
                                   norm=None, alternate_sign=False, dtype=np.float32)
    save_npz(out/"lex011.npz", vectorizer.transform(map(url_text, fresh.url)))
    numeric = np.empty((len(frame), 28), np.float32)
    for i, (index, url) in enumerate(zip(frame.pilot, frame.url)):
        numeric[i] = dev.features.iloc[index][:28] if index >= 0 else url_features(normalize(url)[0])
    assert np.isfinite(numeric).all()
    np.save(out/"numeric011.npy", numeric)
    summary = {k:dict(n=len(g), positive=int(g.label.sum()), groups=int(g.group_id.nunique()))
               for k,g in frame.groupby("split")}
    report = dict(revision=src.REV, source=src.REPO, license="CC-BY-4.0", seed=42,
                  extractor=src.digest(Path("src/phisinglenai/features/web.py")),
                  counts=counts, summary=summary, pilot_retained=int(frame.pilot.ge(0).sum()),
                  hashes={p.name:src.digest(p) for p in out.iterdir()}, shards=src.registry())
    dest = Path("reports/scale-011.json")
    if dest.exists() and json.loads(dest.read_text()) != report:
        raise ValueError("Manifest changed")
    dest.write_text(json.dumps(report, indent=2)+"\n")
    (out/"dataset-metadata.json").write_text(json.dumps(dict(
        id="thomastedison/phisinglenai-scale-011", title="PhisingLenAI Scale 011",
        licenses=[{"name":"CC-BY-4.0"}],
        description="PhreshPhish authors https://huggingface.co/datasets/phreshphish/phreshphish. Derived static features and grouped development partitions only.")))


if __name__ == "__main__":
    package(Path(sys.argv[1]))
