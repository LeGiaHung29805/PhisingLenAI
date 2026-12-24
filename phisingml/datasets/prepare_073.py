"""Consume the six pinned train shards in TEMP, exporting only numerical indicators."""
import json
import os
from pathlib import Path
import time

import numpy as np
import pyarrow.parquet as pq

from .prepare_059 import index,signature,registry,digest,web,REV,REPO,SPLIT
from . import content_073 as content


def process(path,rows,sha):
    assert not path.is_symlink() and digest(path)==sha
    mapping = {r.row_num:r for r in rows.itertuples() if r.coverage==62}
    offset = 0
    ix,values = [],[]
    for batch in pq.ParquetFile(path).iter_batches(batch_size=32,columns=["url","html"]):
        keep = [i for i in range(len(batch)) if i+offset in mapping]
        if not keep:
            offset += len(batch)
            continue
        for i,item in zip(keep,batch.take(keep).to_pylist(),strict=True):
            row = mapping[i+offset]
            url,html = item["url"],item["html"]
            assert web.sha256(web.normalize(url)[0].encode()).hexdigest()==row.url_hash
            assert web.sha256(html.encode()).hexdigest()==row.content_hash
            ix.append(row.Index)
            values.append(content.extract(url,html))
        offset += len(batch)
    assert len(ix)==len(mapping)
    return np.array(ix),np.array(values,np.float32)


def main():
    root = Path(os.environ["TEMP"]).resolve()
    raw,out = root/"ph073-raw",root/"ph073-data"
    assert raw.resolve()==raw
    df = index()
    groups = dict(list(df.groupby("shard")))
    hashes = registry()
    data = np.full((len(df),len(content.NAMES)),np.nan,np.float32)
    todo = set(groups)
    while todo:
        for name in sorted(todo):
            path = raw/name
            saved = raw/(name+".npz")
            if not saved.exists():
                if not path.exists():
                    continue
                ix,x = process(path,groups[name],hashes[name])
                with saved.with_suffix(".tmp").open("wb") as f:
                    np.savez_compressed(f,ix=ix,x=x)
                saved.with_suffix(".tmp").replace(saved)
                path.unlink()
            with np.load(saved,allow_pickle=False) as res:
                data[res["ix"]] = res["x"]
            todo.remove(name)
            print("VERIFIED",name,len(todo),flush=True)
        if todo:
            time.sleep(4)
    valid = df.coverage.to_numpy()==62
    assert np.isfinite(data[valid]).all() and np.isnan(data[~valid]).all()
    out.mkdir()
    target = out/"context073.npy"
    np.save(target,data,allow_pickle=False)
    info = dict(revision=REV,signature=signature(df),split=SPLIT,shards={n:hashes[n] for n in sorted(groups)},
                blocks=content.BLOCKS,sha256=digest(target),extractor=digest(Path(content.__file__)),
                counts=(data[valid]>0).sum(0).tolist())
    (out/"context073.json").write_text(json.dumps(info,indent=2))
    (out/"dataset-metadata.json").write_text(json.dumps(dict(
        id="thomastedison/phisinglenai-context-073",title="PhisingLenAI Context 073",
        licenses=[{"name":"CC-BY-4.0"}],
        description=f"PhreshPhish authors https://huggingface.co/datasets/{REPO}/tree/{REV}. Static pilot train indicators only.")))
    print(info["counts"],flush=True)


if __name__=="__main__":
    main()
