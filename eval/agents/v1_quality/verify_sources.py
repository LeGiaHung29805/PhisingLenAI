"""Verify the bundled EV04 gzip files and original HTML with the standard library."""

import gzip
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ARCHIVE = ROOT / "data/raw/agent-vn/v1-sources"
SUMS_SHA256 = "3186819dba401c14fb87665c29a40a65b63da28bf43615975910edfb6a54b7d1"
MANIFESTS = (
    ("src/phisinglenai/agents/vn_scope8/sources.json", 16),
    ("src/phisinglenai/agents/vn_scope81/additions.json", 6),
    ("v1/overlay/src/phisinglenai/agents/v1_review.json", 7),
)


def sources():
    """Read original source IDs, URLs, timestamps, sizes and payload hashes."""
    receipt = Path(__file__).with_name("baseline") / "rag-receipt.json"
    pinned = json.loads(receipt.read_text(encoding="utf8"))["edition"]["files"]
    rows = {}
    for name, count in MANIFESTS:
        text = (ROOT / name).read_text(encoding="utf8")
        if hashlib.sha256(text.encode()).hexdigest() != pinned[name]:
            raise ValueError(f"Changed source manifest: {name}")
        group = json.loads(text)["sources"]
        if len(group) != count:
            raise ValueError(f"Wrong source count: {name}")
        for row in group.values() if isinstance(group, dict) else group:
            if row["id"] in rows:
                raise ValueError("Duplicate source ID")
            rows[row["id"]] = row
    return rows


def verify(folder=ARCHIVE):
    """Verify the distribution bytes first, then the HTML used by the old evaluator."""
    sums = (folder / "SHA256SUMS").read_bytes()
    if hashlib.sha256(sums).hexdigest() != SUMS_SHA256:
        raise ValueError("Changed SHA256SUMS")
    expected = {line[66:]: line[:64] for line in sums.decode("ascii").splitlines()}
    rows = sources()
    if set(expected) != {sid + ".html.gz" for sid in rows}:
        raise ValueError("Archive IDs differ from source manifests")
    actual = {p.name for p in folder.glob("*.html.gz")}
    if actual != set(expected):
        raise ValueError(f"Missing or extra snapshots: {sorted(actual ^ set(expected))}")
    packed = unpacked = 0
    for sid, row in rows.items():
        path = folder / (sid + ".html.gz")
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 3_100_000:
            raise ValueError(f"Expected a regular gzip file: {path.name}")
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != expected[path.name]:
            raise ValueError(f"Compressed bytes changed: {path.name}")
        html = gzip.decompress(data)
        if len(html) != row["size"] or hashlib.sha256(html).hexdigest() != row["payload_sha256"]:
            raise ValueError(f"HTML differs from original: {path.name}")
        packed += len(data)
        unpacked += len(html)
    return {"files": len(rows), "gzip_bytes": packed, "html_bytes": unpacked}


if __name__ == "__main__":
    try:
        print(json.dumps(verify()))
    except (OSError, ValueError, EOFError, KeyError) as exc:
        sys.exit(f"EV04 verification stopped: {exc}")
