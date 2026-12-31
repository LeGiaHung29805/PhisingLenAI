"""Offline shard processing. Test shards only contribute duplicate keys."""
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
import argparse
from pathlib import Path
from time import sleep

import pyarrow as pa
import pyarrow.parquet as pq

from phisinglenai.features import web
from phisinglenai.features.schema import HTML_LIMIT
from phisingml.datasets.import_sources import RAW, REV, digest, registry, shards

CACHE = Path("data/processed") / REV[:12] / digest(Path(web.__file__))[:12]


def process(item):
    name, expected = item
    path = RAW / name
    output = CACHE / name
    if output.exists():
        return name, pq.ParquetFile(output).metadata.num_rows
    if digest(path) != expected:
        raise ValueError("Checksum mismatch")
    author = name.startswith("test-")
    columns = ["sha256", "url", "html"]
    if not author:
        columns.extend(["date", "lang", "label"])
    records = []
    for batch in pq.ParquetFile(path).iter_batches(batch_size=32, columns=columns):
        for row in batch.to_pylist():
            error = ""
            try:
                web.normalize(row["url"])
            except (ValueError, UnicodeError):
                error = "invalid_url"
            d, u, h, cluster, values = web.extract(
                "https://invalid.invalid" if error else row["url"],
                row["html"], identity_only=author or bool(error))
            if error:
                d = u = ""
            if not author:
                y = {"benign": 0, "phish": 1}.get(row["label"])
                if y is None:
                    error = "unknown_label"
                if not error and len(values) not in (28, 62):
                    raise ValueError("Invalid schema")
            record = dict(snapshot_id=row["sha256"], domain=d, url_hash=u, content_hash=h,
                          cluster=cluster, error=error)
            if not author:
                if len(values) == 62 and values[28] > HTML_LIMIT:
                    values = values[:28]
                record.update(label=y, lang=row["lang"], date=str(row["date"]),
                              features=values, coverage=len(values))
            records.append(record)
    CACHE.mkdir(parents=True, exist_ok=True)
    temp = output.with_suffix(".tmp")
    table = pa.Table.from_pylist(records)
    meta = {"source_sha256": expected, "revision": REV, "created": datetime.now(timezone.utc).isoformat()}
    pq.write_table(table.replace_schema_metadata(meta), temp, compression="zstd")
    temp.replace(output)
    return name, len(records)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--wait", action="store_true")
    p.add_argument("--full", action="store_true")
    args = p.parse_args()
    hashes = registry()
    todo = set(shards(args.full))
    with ProcessPoolExecutor(args.workers) as pool:
        jobs = {}
        while todo or jobs:
            for name in sorted(todo, reverse=True):
                if (RAW/name).exists() or (CACHE/name).exists():
                    jobs[name] = pool.submit(process, (name, hashes[name]))
                    todo.remove(name)
            for name, job in list(jobs.items()):
                if job.done():
                    print(*job.result(), flush=True)
                    del jobs[name]
            if todo and not args.wait:
                raise FileNotFoundError(sorted(todo))
            sleep(2)


if __name__ == "__main__":
    main()
