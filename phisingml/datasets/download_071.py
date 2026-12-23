"""Resume pinned HF train shards alongside the 071 collector."""
import json
import os
from pathlib import Path
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor

from .import_sources import PILOT, META, REPO, REV, digest, registry
from .scale_extract import NEW


def download(name, raw, cache, size, sha):
    path = raw/name
    part = raw/(name+".part")
    url = f"https://huggingface.co/datasets/{REPO}/resolve/{REV}/data/{name}?download=true"
    failures = 0
    while not (cache/(name+".npz")).exists():
        if path.exists():
            time.sleep(3)
            continue
        if part.is_symlink():
            raise ValueError(name)
        start = part.stat().st_size if part.exists() else 0
        if start >= size:
            if start != size or digest(part) != sha:
                raise ValueError(f"Integrity failure {name}")
            part.rename(path)
            print("verified", name, flush=True)
            continue
        subprocess.run(["curl", "-fsSL", "--connect-timeout", "20", "--max-time", "600",
                        "--speed-time", "90", "--speed-limit", "4096", "-C", "-",
                        "-o", str(part), url], stderr=subprocess.PIPE)
        end = part.stat().st_size if part.exists() else 0
        failures = failures+1 if start==end else 0
        if failures >= 50:
            raise TimeoutError(name)
        if failures:
            time.sleep(min(120, 3*failures))


def main():
    root = Path(os.environ["TEMP"])
    raw, cache = root/"ph071-raw", root/"ph071-keys"
    raw.mkdir(exist_ok=True)
    checks = registry()
    sizes = {Path(x["rfilename"]).name:x["size"] for x in json.loads(META.read_bytes())["siblings"]}
    order = [f"train-{i:03}.parquet" for i in PILOT]+list(NEW)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda n: download(n,raw,cache,sizes[n],checks[n]),order))


if __name__ == "__main__":
    main()
