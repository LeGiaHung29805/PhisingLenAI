"""Derive feature channels for 026 without saving raw URLs or labels."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from scipy.sparse import save_npz

from phisingml.datasets.roots_020 import selection, column
from phisingml.datasets.audit_017 import rmit, uci, HASHES, digest
from phisingml.datasets.patch_020 import fingerprints
from phisingml.training.b1_020 import encode, normalize
from phisingml.training.b1_026 import channels


def recover(root):
    def read(item):
        name,frame = item
        cache = root/(name+".indices.npz")
        if cache.exists():
            return
        col = column(name)
        urls = []
        for i,h in zip(frame.row_num,frame.url_hash):
            if h:
                u = normalize(col[int(i)].as_py())[0]
                assert sha256(u.encode()).hexdigest()==h
                urls.append(u)
        write(cache,urls)
        print(name,len(urls),flush=True)
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(read,selection(root).groupby("shard")))


def write(file,urls):
    x,a = encode(urls)
    keys = np.array(list(fingerprints(x,a)),dtype="S64")
    split = channels(urls)
    split.sort_indices()
    np.savez_compressed(file,keys=keys,data=split.data,indices=split.indices,indptr=split.indptr)


def package(root):
    from scipy.sparse import csr_matrix,vstack
    out = root/"data"
    out.mkdir(exist_ok=True)
    for name,reader in [("rmit.xlsx",rmit),("uci.zip",uci)]:
        assert digest(root/name)==HASHES[name]
        file = root/(name+".indices.npz")
        if file.exists():
            continue
        urls = set()
        for raw,_ in reader(root/name):
            if raw.strip().lower().startswith(("http://","https://")):
                try:
                    urls.add(normalize(raw)[0])
                except (UnicodeError,ValueError):
                    continue
        write(file,sorted(urls))
    files = sorted(root.glob("*.indices.npz"))
    assert len(files)==52
    matrices,keys = [],[]
    for path in files:
        with np.load(path) as f:
            k = f["keys"]
            keys.append(k)
            matrices.append(csr_matrix((f["data"],f["indices"],f["indptr"]),shape=(len(k),2**21)))
    x = vstack(matrices,format="csr")
    keys = np.concatenate(keys)
    unique,ix,inv = np.unique(keys,return_index=True,return_inverse=True)
    assert (x!=x[ix][inv.ravel()]).nnz==0
    save_npz(out/"hp026.npz",x[ix])
    np.save(out/"hp026.npy",unique)
    info = dict(rows=len(keys),unique=len(ix),hashes={p.name:digest(p) for p in out.glob("hp026.*")})
    Path("reports/channels-026.json").write_text(json.dumps(info,indent=2)+"\n")
    print(info)
    (out/"dataset-metadata.json").write_text(json.dumps(dict(
        id="thomastedison/phisinglenai-channels-026",title="PhisingLenAI Channels 026",
        licenses=[{"name":"CC-BY-4.0"}],description="Derived B1 URL features only. PhreshPhish authors (HF phreshphish/phreshphish), UCI 967 Prasad and Chandra, RMIT Joshua Dwight DOI 10.25439/rmt.32644527.v1.")))


if __name__ == "__main__":
    root = Path(sys.argv[1])
    recover(root)
    package(root)
