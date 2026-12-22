"""Derive unlabeled integer partitions for verified pilot train snapshots."""
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np
import pyarrow.parquet as pq
import selectolax

from .prepare_059 import index, signature, digest, registry, web, REV, REPO, SPLIT


def skeleton(tree):
    positions = {}
    h = hashlib.sha256()
    for i,node in enumerate(tree.css("*")):
        parent = positions.get(node.parent.mem_id,-1) if node.parent else -1
        h.update(f"{parent}:{node.tag}\0".encode())
        positions[node.mem_id] = i
    return h.hexdigest(),len(positions)


def build(raw,out,wait=0):
    df = index()
    info = json.loads(Path("reports/kaggle-059/dom059.json").read_bytes())
    assert signature(df)==info["signature"] and info["revision"]==REV and info["split"]==SPLIT
    ids = np.full((len(df),4),-1,dtype="<i4")
    maps = [{} for _ in range(3)]
    checks = registry()
    for name,subset in df.groupby("shard"):
        path = raw/name
        stop = time.monotonic()+wait
        while not path.exists() or digest(path)!=checks[name]:
            if time.monotonic()>=stop:
                raise ValueError("Missing or incomplete "+name)
            time.sleep(10)
        assert checks[name]==info["shards"][name]
        mapping = {r.row_num:r for r in subset.itertuples() if r.coverage==62}
        offset = 0
        for batch in pq.ParquetFile(path).iter_batches(batch_size=32,columns=["url","html"]):
            take = [j for j in range(len(batch)) if j+offset in mapping]
            if take:
                for j,r in zip(take,batch.take(take).to_pylist(),strict=True):
                    item = mapping[j+offset]
                    assert web.sha256(web.normalize(r["url"])[0].encode()).hexdigest()==item.url_hash
                    h = hashlib.sha256(r["html"].encode()).hexdigest()
                    assert h==item.content_hash
                    tree = web.LexborHTMLParser(r["html"])
                    dom,n = skeleton(tree)
                    assert n==item.features[29]
                    cluster,_ = web.fingerprint(tree,h)
                    for i,key in enumerate((h,cluster,dom)):
                        ids[item.Index,i] = maps[i].setdefault(key,len(maps[i]))
                    ids[item.Index,3] = n
            offset += len(batch)
        print("VERIFIED",name,len(mapping),flush=True)
    assert np.array_equal((ids>=0).all(axis=1),df.coverage.to_numpy()==62)
    out.mkdir(exist_ok=False)
    path = out/"templates065.npy"
    np.save(path,ids,allow_pickle=False)
    meta = dict(revision=REV,split=SPLIT,signature=signature(df),shards=info["shards"],
                selectolax=selectolax.__version__,sha256=digest(path),extractor=digest(Path(__file__)))
    (out/"templates065.json").write_text(json.dumps(meta,indent=2))
    (out/"dataset-metadata.json").write_text(json.dumps(dict(
        id="thomastedison/phisinglenai-templates-065",title="PhisingLenAI Templates 065",
        licenses=[{"name":"CC-BY-4.0"}],
        description=f"PhreshPhish authors, https://huggingface.co/datasets/{REPO}/tree/{REV}. Unlabeled static partition codes, pilot training only.")))


if __name__=="__main__":
    build(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 0)
