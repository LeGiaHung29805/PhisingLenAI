"""Prepare a new validation cohort from previously unused PhreshPhish train shards."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

from phisingml.datasets.extract import CACHE, process
from phisingml.datasets.import_sources import META, digest, fetch, registry, shards
from phisingml.datasets.split_groups import KEYS, check, components

COHORT = tuple(f"train-{i:03}.parquet" for i in (7, 27, 47))


def prepare_shard(item):
    name, sha, size = item
    fetch((name, sha), free_reserve=2_000_000_000, expected_size=size)
    output = CACHE / name
    result = process((name, sha))
    if pq.ParquetFile(output).schema_arrow.metadata.get(b"source_sha256") != sha.encode():
        raise ValueError("Stale cache")
    print(*result, flush=True)
    return name


def remove_overlap(new, prior, vietnam_domains):
    original = len(new)
    joined = pd.concat([prior[list(KEYS)], new[list(KEYS)]], ignore_index=True)
    groups = components(joined)
    new = new.assign(group_id=groups[len(prior):])
    touched = set(groups[:len(prior)]) | set(new.loc[new.domain.isin(vietnam_domains), "group_id"])
    keep = ~new.group_id.isin(touched)
    kept = new[keep]
    valid = kept.error.eq("") & kept.label.isin([0, 1]) & kept.coverage.isin([28, 62])
    clean = kept[valid].copy()
    for key in ("snapshot_id", "url_hash", "content_hash"):
        proper = clean[key] != ""
        labels = clean[proper].groupby(key).label.nunique()
        clean = clean[~clean[key].isin(labels.index[labels > 1])]
    for key in ("snapshot_id", "url_hash", "content_hash"):
        clean = clean[~(clean[key].ne("") & clean.duplicated(key))]
    return clean, {"source_rows": original, "group_overlap": int((~keep).sum()),
                   "invalid": int((~valid).sum()), "duplicates_or_conflicts": int(valid.sum()-len(clean))}


def main(out):
    hashes = registry()
    baseline = shards()
    if set(baseline).intersection(COHORT):
        raise ValueError("New validation overlaps previous shard list")
    repo = json.loads(META.read_bytes())
    sizes = {Path(item["rfilename"]).name: item["lfs"]["size"]
             for item in repo["siblings"] if item["rfilename"].startswith("data/")}
    with ProcessPoolExecutor(max_workers=3) as pool:
        list(pool.map(prepare_shard, [(name, hashes[name], sizes[name]) for name in COHORT]))
    prior = pd.concat([pd.read_parquet(CACHE / name, columns=list(KEYS)) for name in baseline],
                      ignore_index=True)
    blocks = []
    for name in COHORT:
        block = pd.read_parquet(CACHE / name)
        block["shard"] = name
        block["row_num"] = range(len(block))
        blocks.append(block)
    # Keep candidate and reference evaluation on the same frozen set.
    new, counts = remove_overlap(pd.concat(blocks, ignore_index=True), prior, set())
    if set(new.label) != {0, 1}:
        raise ValueError("Validation requires both classes")
    old = prior.assign(part="previous", group_id=-1)
    check(pd.concat([old, new.assign(part="independent_validation")]), "part")
    out.mkdir(parents=True, exist_ok=False)
    path = out / "samples.parquet"
    new.to_parquet(path, index=False)
    manifest = {"revision": repo["sha"], "shards": {n: hashes[n] for n in COHORT},
                "samples_sha256": digest(path), "counts": counts, "n": len(new),
                "positive": int(new.label.sum()), "groups": int(new.group_id.nunique())}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf8")
    print(json.dumps(manifest, indent=2), flush=True)


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("out", type=Path)
    main(args.parse_args().out)
