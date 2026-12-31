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


def receive_training_shard(stream, name, root, *, source, delete_after=None):
    """Stream into a fresh private quarantine. Accept only the verified PhreshPhish train map."""
    from datetime import UTC, datetime
    from tempfile import mkdtemp

    if name not in {f"train-{i:03}.parquet" for i in range(56)}:
        raise ValueError("Expected an original training shard")
    received = datetime.now(UTC)
    if delete_after is not None and (delete_after.tzinfo is None or delete_after <= received):
        raise ValueError("Invalid retention deadline")
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    folder = Path(mkdtemp(prefix="quarantine-", dir=root))
    staging = folder / "object.part"
    with staging.open("xb") as out:
        shutil.copyfileobj(stream, out, length=1024 * 1024)
    checksum = digest(staging)
    allowed = (source.get("source") == REPO and source.get("revision") == REV
               and source.get("license") == "CC-BY-4.0" and source.get("license_status") == "APPROVED"
               and source.get("label_map") == {"benign": 0, "phish": 1})
    status = "PENDING"
    if allowed:
        # Compare to the pinned upstream LFS digest, not a checksum supplied by the sender.
        status = "APPROVED" if checksum == registry().get(name) else "REJECTED"
    path = folder / (name if status == "APPROVED" else "object.quarantine")
    staging.rename(path)
    receipt = dict(source=REPO, uri=f"https://huggingface.co/datasets/{REPO}/resolve/{REV}/data/{name}",
                   revision=REV, license=source.get("license"), license_status=status,
                   received_at=received.isoformat(), delete_after=delete_after.isoformat() if delete_after else None,
                   checksum=checksum, object_path=path.name,
                   label_map={"benign": 0, "phish": 1} if status == "APPROVED" else None)
    manifest = folder / "manifest.json"
    manifest.write_text(json.dumps(receipt, sort_keys=True), encoding="utf8")
    return manifest


def approved_training_shard(manifest, *, source):
    """Recheck live source rights and retention before handing an object to offline processing."""
    from datetime import UTC, datetime

    record = json.loads(manifest.read_bytes())
    name = record["object_path"]
    path = manifest.parent / name
    if (record["license_status"] != "APPROVED"
            or any(record[k] != source.get(k) for k in ("source", "revision", "license", "license_status", "label_map"))
            or record["source"] != REPO or record["revision"] != REV or record["license"] != "CC-BY-4.0"
            or record["label_map"] != {"benign": 0, "phish": 1}
            or name not in {f"train-{i:03}.parquet" for i in range(56)}
            or path.is_symlink() or not path.is_file()
            or (record["delete_after"] and datetime.fromisoformat(record["delete_after"]) <= datetime.now(UTC))
            or record["checksum"] != registry().get(name) or digest(path) != record["checksum"]):
        raise ValueError("Shard is not eligible for processing")
    return path
