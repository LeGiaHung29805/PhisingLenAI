"""Prepare only static B1 inputs and identity keys from unused train shards."""
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from tempfile import TemporaryDirectory

import pyarrow as pa
import pyarrow.parquet as pq

from phisinglenai.features import web
from phisingml.datasets import import_sources as src

OLD = {7, 27, 47, 10, 30, 50}
NEW = tuple(f"train-{i:03}.parquet" for i in range(56) if i not in OLD.union(src.PILOT))
ROOT = Path("data/processed") / src.REV[:12] / ("b1-scale-"+src.digest(Path(web.__file__))[:12])


def process(name, expected):
    if name not in NEW:
        raise ValueError(name)
    out = ROOT/name
    if out.exists() and pq.ParquetFile(out).schema_arrow.metadata[b"sha"] == expected.encode():
        return name
    with TemporaryDirectory(dir=ROOT) as tmp:
        src.RAW = Path(tmp)
        path = src.fetch((name, expected), free_reserve=1500000000)
        rows = []
        cols = ["url", "html", "sha256", "label", "lang"]
        for batch in pq.ParquetFile(path).iter_batches(batch_size=16, columns=cols, use_threads=False):
            for row in batch.to_pylist():
                try:
                    u, _ = web.normalize(row["url"])
                except (ValueError, UnicodeError):
                    u = ""
                d, uh, h, c, _ = web.extract(u or "https://invalid.invalid", row["html"], identity_only=True)
                y = {"benign": 0, "phish": 1}.get(row["label"], -1)
                rows.append(dict(snapshot_id=row["sha256"], domain=d if u else "",
                                 url_hash=uh if u else "", content_hash=h, cluster=c,
                                 label=y, lang=row["lang"], url=row["url"] if u else ""))
        stage = Path(tmp)/"rows.parquet"
        pq.write_table(pa.Table.from_pylist(rows).replace_schema_metadata({"sha":expected}), stage)
        stage.replace(out)
        return name


if __name__ == "__main__":
    ROOT.mkdir(parents=True, exist_ok=True)
    hashes = src.registry()
    with ProcessPoolExecutor(5) as pool:
        work = {pool.submit(process, n, hashes[n]): n for n in NEW}
        for f in as_completed(work):
            print("failed" if f.exception() else "ready", work[f], type(f.exception()).__name__, flush=True)
    if any(f.exception() for f in work):
        raise RuntimeError("Retry missing shards")
