"""Prepare root-only patches keyed by exact original B1 feature fingerprints."""
import hashlib
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

import numpy as np
from scipy.sparse import save_npz

from phisingml.datasets.audit_017 import uci, rmit, HASHES, digest
from phisingml.training.b1_020 import normalize, encode, policy_sha, POLICY


def fingerprints(x, a):
    x.sort_indices()
    for i, row in enumerate(a):
        j, k = x.indptr[i:i+2]
        yield hashlib.sha256(row.tobytes()+x.indices[j:k].tobytes()+x.data[j:k].tobytes()).hexdigest()


def export(root, name, urls):
    originals = sorted(set(urls))
    x,a = encode(originals, original=True)
    assert (a[:,3]==0).all()
    keys = np.array(list(fingerprints(x,a)),dtype="S64")
    xx,aa = encode(originals)
    assert (aa[:,3]==1).all() and (aa[:,5]==1).all()
    seen = {}
    for k, after in zip(keys,fingerprints(xx,aa)):
        assert seen.setdefault(k,after)==after
    np.savez_compressed(root/(name+".npz"),keys=keys,a=aa)
    save_npz(root/(name+"-text.npz"),xx)
    print(name,len(keys),len(seen),flush=True)


def external(root):
    for name, reader in [("uci.zip",uci),("rmit.xlsx",rmit)]:
        assert digest(root/name)==HASHES[name]
        for url,_ in reader(root/name):
            try:
                u,_ = normalize(url)
            except (ValueError,UnicodeError):
                continue
            if not urlsplit(u).path:
                yield u


def package(root, part):
    folder = root/"derived"
    folder.mkdir(exist_ok=True)
    if part == "external":
        export(folder,"outside020",external(root))
        return
    files = list(root.glob("train-*.parquet.roots"))
    assert len(files)==50
    # Include the synthetic empty counterparts of slash roots in the 019 diagnostic.
    from phisingml.datasets.pairs_019 import pair
    assert digest(root/"uci.zip")==HASHES["uci.zip"]
    reverse = set()
    for url,_ in uci(root/"uci.zip"):
        try:
            item = pair(url)
        except (ValueError,UnicodeError):
            continue
        if item and item[0].endswith("/"):
            reverse.add(item[1])
    export(folder,"reverse020",reverse)
    export(folder,"dev020",(u for p in files for u in json.loads(p.read_bytes())))
    hashes = {p.name:digest(p) for p in sorted(folder.glob("*.npz"))}
    assert len(hashes)==6
    Path("reports/root-020.json").write_text(json.dumps(dict(policy=POLICY,policy_sha=policy_sha(),
        hashes=hashes),indent=2)+"\n")
    (folder/"dataset-metadata.json").write_text(json.dumps(dict(
        id="thomastedison/phisinglenai-root-020", title="PhisingLenAI Root 020",
        licenses=[{"name":"CC-BY-4.0"}],
        description="B1 root slash feature patches only. PhreshPhish authors (HF phreshphish/phreshphish), UCI 967 Prasad and Chandra, RMIT Joshua Dwight DOI 10.25439/rmt.32644527.v1.")))


if __name__ == "__main__":
    package(Path(sys.argv[1]),sys.argv[2])
