"""Freeze grouped train/calibration/validation/test and isolate AUTHOR_TEST."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import tldextract

from phisinglenai.features.schema import HTML_LIMIT
from phisingml.datasets.extract import CACHE
from phisingml.datasets.import_sources import REPO, REV, digest, registry, shards

SEED = 42
KEYS = ("domain", "content_hash", "url_hash", "cluster", "snapshot_id")
FEATURES = Path("src/phisinglenai/features")


def components(df):
    parent = list(range(len(df)))

    def find(x):
        while x != parent[x]:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for key in KEYS:
        seen = {}
        for i, v in enumerate(df[key]):
            if v:
                j = seen.setdefault(v, i)
                if i != j:
                    a, b = find(i), find(j)
                    parent[max(a, b)] = min(a, b)
    return np.array([find(i) for i in range(len(df))])


def allocate(df, k):
    # Greedy placement of intact groups balances each class across buckets.
    counts = pd.crosstab(df.group_id, df.label).reindex(columns=[0, 1], fill_value=0)
    if len(counts) < k or (counts.sum() == 0).any():
        raise ValueError("Insufficient independent groups or classes")
    counts = counts.sample(frac=1, random_state=SEED)
    amounts = counts.to_numpy() / counts.sum().to_numpy()
    loads = np.zeros((k, 2))
    mapping = {}
    for i in np.argsort(-amounts.max(axis=1), kind="stable"):
        group = int(counts.index[i])
        target = int((loads @ amounts[i]).argmin())
        loads[target] += amounts[i]
        mapping[group] = target
    return df.group_id.map(mapping)


def check(df, by="split"):
    for key in (*KEYS, "group_id"):
        subset = df.loc[df[key] != "", [key, by]]
        if (subset.groupby(key)[by].nunique() > 1).any():
            raise ValueError(f"Leakage: {key} crosses {by}")


def freeze(df):
    df = df.reset_index(drop=True)
    df["group_id"] = components(df)
    author = df.author
    reason = df.error.copy()
    reason.loc[~author & df.group_id.isin(df.loc[author, "group_id"])] = "author_overlap"
    for key in ["snapshot_id", "content_hash", "url_hash"]:
        ok = ~author & reason.eq("") & df[key].ne("")
        labels = df[ok].groupby(key).label.nunique()
        reason.loc[ok & df[key].isin(labels[labels > 1].index)] = "conflict"
    for key in ["snapshot_id", "content_hash", "url_hash"]:
        ok = ~author & reason.eq("") & df[key].ne("")
        repeated = df[ok].duplicated(key)
        reason.loc[repeated[repeated].index] = "duplicate"
    excluded = df.loc[~author & reason.ne(""), ["snapshot_id", "shard"]].copy()
    excluded["reason"] = reason.loc[excluded.index]
    df = df[author | reason.eq("")].copy()
    author = df.author
    df["split"] = "AUTHOR_TEST"
    df["fold"] = -1
    parts = ["train"]*7 + ["calibration", "validation", "test"]
    df.loc[~author, "split"] = allocate(df[~author], 10).map(dict(enumerate(parts)))
    train = df.split.eq("train")
    df.loc[train, "fold"] = allocate(df[train], 5)
    check(df)
    check(df[train], "fold")
    return df, excluded


def main(full=False):
    files = shards(full)
    hashes = registry()
    blocks = []
    for name in files:
        path = CACHE / name
        meta = pq.ParquetFile(path).schema_arrow.metadata
        if meta[b"source_sha256"].decode() != hashes[name] or meta[b"revision"].decode() != REV:
            raise ValueError("Wrong source")
        block = pd.read_parquet(path)
        block["author"] = name.startswith("test-")
        block["shard"] = name
        block["row_num"] = np.arange(len(block))
        blocks.append(block)
    all_rows = pd.concat(blocks, ignore_index=True)
    if all_rows.author.sum() != 168060:
        raise ValueError("Missing author exclusion rows")
    df, excluded = freeze(all_rows)
    internal = df.loc[~df.author].copy()
    # Oversize inputs have only B1 eligibility, even when available for deduplication.
    internal["features"] = internal.features.map(lambda a: a[:28] if len(a)>28 and a[28]>HTML_LIMIT else a)
    internal["coverage"] = internal.features.map(len)
    internal["synthetic"] = False
    split = df[["snapshot_id", "group_id", "split", "fold"]].copy()
    split["seed"] = SEED
    split["split_version"] = "group-v1"
    dest = Path("data/splits") / CACHE.name / ("full" if full else "pilot")
    dest.mkdir(parents=True, exist_ok=True)
    csv = split.to_csv(index=False, lineterminator="\n").encode()
    if (dest/"splits.csv").exists() and (dest/"splits.csv").read_bytes() != csv:
        raise ValueError("Frozen split changed. Use a new revision.")
    if (dest/"manifest.json").exists():
        previous = json.loads((dest/"manifest.json").read_bytes())
        if (previous["hashes"] != {n: hashes[n] for n in files}
                or previous["schema"] != digest(FEATURES/"schema.json")
                or previous["extractor"] != digest(FEATURES/"web.py")
                or previous["psl"] != digest(Path(tldextract.__file__).parent/".tld_set_snapshot")
                or any(digest(dest/name) != value for name,value in previous["checksums"].items())):
            raise ValueError("Frozen input changed. Use a new revision.")
        print("Reproduced identical split. Retaining frozen manifest and files:", dest)
        return
    (dest/"splits.csv").write_bytes(csv)
    internal[["snapshot_id", "label"]].astype({"label":"int8"}).to_parquet(dest/"labels.parquet", index=False)
    internal.drop(columns=["label", "author", "error"]).to_parquet(dest/"samples.parquet", index=False)
    excluded.to_parquet(dest/"quarantine.parquet", index=False)
    df.loc[df.author, [*KEYS, "group_id", "split"]].to_parquet(dest/"author_keys.parquet", index=False)
    summary = {}
    for key, part in internal.groupby("split"):
        summary[key] = dict(n=len(part), positive=int(part.label.sum()), groups=part.group_id.nunique(),
                            domains=part.domain.nunique(), paired=int((part.coverage==62).sum()),
                            largest_group=int(part.group_id.value_counts().max()),
                            languages=part.lang.value_counts().to_dict())
    manifest = dict(source=REPO, revision=REV, uri=f"https://huggingface.co/datasets/{REPO}",
                    license="CC-BY-4.0", license_status="APPROVED", use="local research",
                    received_at=datetime.now(timezone.utc).isoformat(), delete_after=None,
                    hashes={n: hashes[n] for n in files}, author_keys=int(df.author.sum()),
                    label_map={"benign":0,"phish":1}, seed=SEED, summary=summary,
                    excluded=dict(Counter(excluded.reason)), input_rows=int((~all_rows.author).sum()),
                    extractor=digest(FEATURES/"web.py"), schema=digest(FEATURES/"schema.json"),
                    psl=digest(Path(tldextract.__file__).parent/".tld_set_snapshot"),
                    checksums={p.name:digest(p) for p in sorted(dest.iterdir()) if p.suffix in (".parquet",".csv")})
    (dest/"manifest.json").write_text(json.dumps(manifest,indent=2), encoding="utf8")
    print(dest, manifest["excluded"])
    for k, stats in summary.items():
        print(k, {i:v for i,v in stats.items() if i != "languages"})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--full", action="store_true")
    main(parser.parse_args().full)
