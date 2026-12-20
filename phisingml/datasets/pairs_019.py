"""Create static slash pairs. Only use rows matched to the 017 diagnostic set on Kaggle."""
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

import numpy as np

from phisinglenai.features.web import normalize, url_features
from phisingml.datasets.audit_017 import HASHES, uci, digest, export


def pair(raw):
    url, _ = normalize(raw)
    p = urlsplit(url)
    if p.scheme != "https" or p.query or p.path not in ("", "/"):
        return None
    return url, url[:-1] if p.path else url + "/"


def package(root):
    raw = root / "uci.zip"
    assert digest(raw) == HASHES["uci.zip"]
    audit = json.loads(Path("reports/audit-017.json").read_bytes())
    assert digest(Path("src/phisinglenai/features/web.py")) == audit["extractor"]
    buckets = [{}, {}]
    for url, label in uci(raw):
        try:
            item = pair(url)
        except (ValueError, UnicodeError):
            continue
        if item:
            buckets[label][item[0]] = item[1]
    rng = np.random.default_rng(42)
    rows, labels = [], []
    for label, bucket in enumerate(buckets):
        items = list(bucket.items())
        for i in rng.permutation(len(items))[:10000]:
            rows.extend(items[i])
            labels.extend([label, label])
    folder = root / "pairs"
    folder.mkdir()
    export(folder, "pair019", rows, np.repeat(np.arange(len(rows)//2), 2), ["pair"]*len(rows), labels)
    np.save(folder/"pair019.npy", np.asarray([url_features(u) for u in rows], dtype=np.float32))
    manifest = dict(source=digest(raw), seed=42, eligible=[len(b) for b in buckets],
                    hashes={p.name:digest(p) for p in sorted(folder.iterdir())})
    Path("reports/pairs-019.json").write_text(json.dumps(manifest, indent=2)+"\n")
    print(manifest)
    (folder/"dataset-metadata.json").write_text(json.dumps(dict(
        id="thomastedison/phisinglenai-pairs-019", title="PhisingLenAI Pairs 019",
        licenses=[{"name":"CC-BY-4.0"}],
        description="Static feature pairs with and without root slash. Derived from PhiUSIIL, UCI 967, Arvind Prasad and Shalini Chandra. No URL text.")))


if __name__ == "__main__":
    package(Path(sys.argv[1]))
