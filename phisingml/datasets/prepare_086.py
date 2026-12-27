"""Package train-only PhreshPhish evidence for a private and offline Kaggle audit."""
import json
from pathlib import Path
import sys
import time

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from . import snapshot_086
from .prepare_059 import REV, REPO, SPLIT, digest, signature, web


def training_index(root, ref):
    src = root / "data/splits/434367634ddb/pilot"
    meta = json.loads((src / "manifest.json").read_bytes())
    assert meta["revision"] == ref["revision"] == REV and meta["source"] == REPO
    assert meta["license_status"] == "APPROVED" and digest(Path(web.__file__)) == meta["extractor"]
    assert digest(Path(web.tldextract.__file__).parent / ".tld_set_snapshot") == meta["psl"]
    assert meta["checksums"]["splits.csv"] == digest(src / "splits.csv") == ref["split"] == SPLIT
    path = src / "samples.parquet"
    assert digest(path) == meta["checksums"][path.name]
    df = pd.read_parquet(path, filters=[("split", "=", "train")], columns=[
        "shard", "row_num", "snapshot_id", "url_hash", "content_hash", "date", "lang",
        "group_id", "coverage", "features"]).reset_index(drop=True)
    assert len(df) == 10889 and df.group_id.nunique() == 9169 and df.coverage.eq(62).sum() == 10787
    assert not df.duplicated(["shard", "row_num"]).any() and signature(df) == ref["signature"]
    expected = {f"train-{j:03}.parquet" for j in [0, 1, 14, 28, 42, 54]}
    assert set(df.shard) == set(ref["shards"]) == expected
    return df


def verify_source(item, raw):
    assert raw["sha256"] == item.snapshot_id and str(raw["date"]) == item.date
    assert (raw["lang"] or "") == ("" if pd.isna(item.lang) else item.lang)
    assert web.sha256(web.normalize(raw["url"])[0].encode()).hexdigest() == item.url_hash
    data = (raw["html"] or "").encode()
    assert (web.sha256(data).hexdigest() if data.strip() else "") == item.content_hash
    if item.coverage == 62:
        assert len(data) == item.features[28]
    return {"phish": 1, "benign": 0}[raw["label"]]


def verify_shard(path, expected, rows, labels, measures):
    assert path.is_file() and not path.is_symlink() and digest(path) == expected
    mapping = {row.row_num: row for row in rows.itertuples()}
    offset = 0
    columns = ["sha256", "date", "lang", "url", "html", "target", "label"]
    for batch in pq.ParquetFile(path).iter_batches(batch_size=32, columns=columns):
        keep = [j for j in range(len(batch)) if offset+j in mapping]
        if keep:
            for j, raw in zip(keep, batch.take(keep).to_pylist(), strict=True):
                row = mapping.pop(offset+j)
                i = row.Index
                assert labels[i] == -1
                labels[i] = verify_source(row, raw)
                if row.coverage == 62:
                    measures[i] = snapshot_086.inspect_html(raw["url"], raw["html"], raw["target"])
        offset += len(batch)
    assert not mapping


def build(root, raw, out, wait=0):
    assert __debug__ and raw.is_dir() and not raw.is_symlink() and not out.exists()
    start = time.monotonic()
    ref = json.loads(Path("reports/kaggle-059/dom059.json").read_bytes())
    df = training_index(root, ref)
    labels = np.full(len(df), -1, dtype=np.int8)
    measures = np.full((len(df), len(snapshot_086.NAMES)), -1, dtype=np.int8)
    pending = dict(list(df.groupby("shard")))
    while pending:
        for name in sorted(list(pending)):
            if (raw / name).exists():
                verify_shard(raw / name, ref["shards"][name], pending.pop(name), labels, measures)
                print("VERIFIED", name, len(pending), "remaining", flush=True)
        if pending:
            if time.monotonic() - start > wait:
                raise TimeoutError("Awaiting pinned train inputs")
            time.sleep(3)
    full = df.coverage.to_numpy() == 62
    assert np.isin(labels, [0, 1]).all()
    assert np.isin(measures[full], [0, 1]).all() and (measures[~full] == -1).all()
    out.mkdir()
    path = out / "snapshot086.npz"
    codes = {k: pd.factorize(df[k])[0].astype("<i4") for k in ("url_hash", "snapshot_id", "content_hash")}
    assert all((v >= 0).all() for v in codes.values())
    np.savez_compressed(path, source=labels, flags=measures, **codes)
    info = {k: ref[k] for k in ("revision", "split", "signature", "shards")}
    info.update(names=snapshot_086.NAMES, sha256=digest(path), rows=len(df), full=int(full.sum()),
                extractor=digest(Path(snapshot_086.__file__)), packager=digest(Path(__file__)),
                source="thomastedison/phisinglenai-snapshots-086")
    (out / "snapshot086.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    (out / "dataset-metadata.json").write_text(json.dumps(dict(
        id=info["source"], title="PhisingLenAI Snapshots 086", licenses=[{"name": "CC-BY-4.0"}],
        description=f"PhreshPhish authors https://huggingface.co/datasets/{REPO}/tree/{REV}. "
                    "Derived pilot train labels, equality codes and static audit flags only.")))
    print("PACKED", path.stat().st_size, "bytes", round(time.monotonic()-start, 1), "seconds")


if __name__ == "__main__":
    build(*(Path(k) for k in sys.argv[1:4]), wait=int(sys.argv[4]) if len(sys.argv) > 4 else 0)
