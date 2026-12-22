"""Static, label-free suffix counts for PhreshPhish 011 train groups only."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.sparse import save_npz, vstack, csr_matrix
from sklearn.feature_extraction import FeatureHasher

from phisingml.datasets.roots_020 import CACHE, KEYS, NEW, column, components, src
from phisingml.datasets.patch_020 import fingerprints
from phisingml.training.b1_020 import canonical, encode, normalize


def select(root):
    lock = json.loads(Path("reports/scale-011.json").read_bytes())
    assert src.digest(root/"split011.npz")==lock["hashes"]["split011.npz"]
    split = np.load(root/"split011.npz")
    allowed = np.unique(split["groups"][split["splits"]=="train"])
    assert len(allowed)==72208
    blocks = []
    for name in src.shards(True):
        path = (CACHE.parent/"scale011-keys" if name in NEW else CACHE)/name
        meta = pq.ParquetFile(path).schema_arrow.metadata
        assert meta.get(b"sha",meta.get(b"source_sha256")).decode()==lock["shards"][name]
        block = pd.read_parquet(path,columns=list(KEYS))
        block["shard"] = name
        block["row_num"] = np.arange(len(block))
        blocks.append(block)
    frame = pd.concat(blocks,ignore_index=True)
    rows = frame[np.isin(components(frame),allowed)&frame.url_hash.ne("")]
    assert rows.shard.str.startswith("train-").all()
    return rows


def touching(host,path,ip,combined):
    start = host.rfind(".")
    if ip or start<1 or start==len(host)-1:
        return []
    # HashingVectorizer collapses runs of whitespace before char n-grams.
    import re
    text = re.sub(r"\s\s+"," ",host+" "+path.lower()) if combined else host
    return [text[i:i+n] for n in range(2,6)
            for i in range(max(0,start-n+1),min(len(host),len(text)-n+1))]


def prepare(item):
    root,name,frame = item
    target = root/(name+".npz")
    if target.exists():
        return
    col = column(name)
    urls = []
    for i,h in zip(frame.row_num,frame.url_hash):
        u = normalize(col[int(i)].as_py())[0]
        assert sha256(u.encode()).hexdigest()==h
        urls.append(canonical(u))
    x,a = encode(urls)
    parts = [urlsplit(u) for u in urls]
    info = dict(keys=np.array(list(fingerprints(x,a)),dtype="S64"))
    for key,width in (("old",21),("new",20)):
        vec = FeatureHasher(n_features=2**width,input_type="string",alternate_sign=False,dtype=np.float32)
        mat = vec.transform(touching(p.hostname,p.path,ip,key=="old") for p,ip in zip(parts,a[:,19]))
        mat.sort_indices()
        if key=="old":
            assert (x-mat).min()>=0
        info.update({key+k:getattr(mat,k) for k in ("data","indices","indptr")})
    info["tail"] = np.array([sha256(p.hostname.rsplit(".",1)[-1].encode()).hexdigest()
                             if not ip and p.hostname.rfind(".")>0 else "" for p,ip in zip(parts,a[:,19])])
    np.savez_compressed(target,**info)
    print(name,len(parts),flush=True)


def package(root):
    groups = [(root,n,f) for n,f in select(root).groupby("shard")]
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(prepare,groups))
    out = root/"inputs"
    out.mkdir(exist_ok=True)
    files = [root/(name+".npz") for _,name,_ in groups]
    items = [dict(np.load(path)) for path in files]
    keys = np.concatenate([t["keys"] for t in items])
    unique,ix,inv = np.unique(keys,return_index=True,return_inverse=True)
    tails = np.concatenate([t["tail"] for t in items])
    assert np.array_equal(tails,tails[ix][inv])
    codes = np.where(tails=="",-1,np.unique(tails,return_inverse=True)[1])
    np.savez_compressed(out/"tails044.npz",keys=unique,tail=codes[ix])
    for key,width in (("old",21),("new",20)):
        mat = vstack([csr_matrix(tuple(t[key+k] for k in ("data","indices","indptr")),
                      shape=(len(t["keys"]),2**width)) for t in items],format="csr")
        assert (mat!=mat[ix][inv]).nnz==0
        save_npz(out/(key+"044.npz"),mat[ix])
    report = dict(rows=len(keys),unique=len(unique),revision=src.REV,
                  hashes={p.name:src.digest(p) for p in out.glob("*.npz")})
    Path("reports/suffix-044.json").write_text(json.dumps(report,indent=2)+"\n")
    (out/"dataset-metadata.json").write_text(json.dumps(dict(
        id="thomastedison/phisinglenai-suffix-044",title="PhisingLenAI Suffix 044",
        licenses=[{"name":"CC-BY-4.0"}],description="PhreshPhish authors, HF phreshphish/phreshphish. Train group derived hashed counts and anonymous suffix codes.")))
    print(report,flush=True)


if __name__=="__main__":
    package(Path(sys.argv[1]))
