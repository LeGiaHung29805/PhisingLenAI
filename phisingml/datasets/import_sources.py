"""Download pinned public PhreshPhish shards, verifying every LFS hash before use."""
import argparse
import hashlib
import json
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = "phreshphish/phreshphish"
REV = "eca603e0ecd4f698f8d4d226c088659e72681239"
RAW = Path("data/raw")
PILOT = (0, 1, 14, 28, 42, 54)
META = RAW / "phresh-meta.json"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def download(url, path):
    subprocess.run(["curl", "-fsSL", "--retry", "7", "--retry-all-errors",
                    "--retry-max-time", "360", "--connect-timeout", "25",
                    "--max-time", "240", "-o", str(path), url], check=True)


def registry():
    RAW.mkdir(parents=True, exist_ok=True)
    if not META.exists():
        download(f"https://huggingface.co/api/datasets/{REPO}/revision/{REV}?blobs=true", META)
    info = json.loads(META.read_bytes())
    if info["sha"] != REV or info["cardData"]["license"] != "cc-by-4.0" or info["id"].lower() != REPO:
        raise ValueError("Unapproved revision, source or license")
    return {Path(x["rfilename"]).name: x["lfs"]["sha256"]
            for x in info["siblings"] if x["rfilename"].startswith("data/")}


def shards(full=False):
    return ([f"train-{i:03}.parquet" for i in (range(56) if full else PILOT)]
            + [f"test-{i:03}.parquet" for i in range(21)])


def fetch(item, *, free_reserve=4_000_000_000, expected_size=0):
    name, expected = item
    path = RAW / name
    if path.exists():
        if digest(path) != expected:
            raise ValueError(f"Quarantine {name}: checksum mismatch")
        return path
    if shutil.disk_usage(RAW).free < free_reserve + expected_size:
        raise OSError("Insufficient space for another shard")
    temp = path.with_suffix(".parquet.part")
    download(f"https://huggingface.co/datasets/{REPO}/resolve/{REV}/data/{name}", temp)
    if digest(temp) != expected:
        raise ValueError(f"Quarantine {name}: checksum mismatch")
    temp.rename(path)
    print("verified", name, flush=True)
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    hashes = registry()
    with ThreadPoolExecutor(args.workers) as pool:
        list(pool.map(fetch, [(n, hashes[n]) for n in shards()]))
