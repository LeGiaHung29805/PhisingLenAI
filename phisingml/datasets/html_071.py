"""Package verified static features, isolate pilot templates and preserve intact groups."""
from pathlib import Path
import json
import sys
import os
import time

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from .prepare_071 import index, signature, digest, REV, REPO, NEW, skeleton, web, HTML_LIMIT
from .import_sources import PILOT
from phisingml.training.templates_065 import combined_groups


def extract(path,rows,pilot):
    name = path.name
    lock = json.loads(Path("reports/scale-011.json").read_bytes())
    assert lock["revision"]==REV and digest(path)==lock["shards"][name]
    mapping = {int(r.row_num):r for r in rows.itertuples()}
    data = []
    offset = 0
    for batch in pq.ParquetFile(path).iter_batches(batch_size=32,columns=["url","html"]):
        keep = [i for i in range(len(batch)) if i+offset in mapping]
        if keep:
            for i,item in zip(keep,batch.take(keep).to_pylist(),strict=True):
                row = mapping[offset+i]
                html = item["html"] or ""
                url,host = web.normalize(item["url"])
                assert web.sha256(url.encode()).hexdigest()==row.url_hash
                raw = html.encode()
                assert (web.sha256(raw).hexdigest() if raw.strip() else "")==row.content_hash
                if not raw.strip() or len(raw)>HTML_LIMIT:
                    continue
                tree = web.LexborHTMLParser(html)
                dom,n = skeleton(tree)
                if pilot:
                    assert n==row.features[29]
                    data.append((row.Index,dom if n>=20 else ""))
                else:
                    cluster,bc = web.html_features(html,host,len(raw),tree)
                    assert cluster==row.cluster
                    values = web.url_features(url)+bc
                    assert len(values)==62 and values[29]==n
                    data.append((row.order,dom if n>=20 else "",values))
        offset += len(batch)
    return data


def collect(raw,cache):
    assert raw.resolve()==Path(os.environ["TEMP"]).resolve()/"ph071-raw"
    frame = pd.read_parquet(cache/"selected.parquet")
    pilot = index()
    subsets = {**dict(list(pilot[pilot.coverage==62].groupby("shard"))),
               **dict(list(frame.groupby("shard")))}
    assert len(subsets)==50
    while True:
        remaining = [s for s in subsets if not (cache/(s+".npz")).exists()]
        if not remaining:
            break
        ready = [s for s in remaining if (raw/s).is_file()]
        if not ready:
            time.sleep(5)
            continue
        for name in ready:
            path = raw/name
            assert path.resolve()==raw.resolve()/name and not path.is_symlink()
            is_pilot = name not in NEW
            data = extract(path,subsets[name],is_pilot)
            assert data
            info = dict(ix=np.array([r[0] for r in data]),dom=np.array([r[1] for r in data]))
            if not is_pilot:
                info["x"] = np.array([r[2] for r in data],np.float32)
            dest = cache/(name+".npz")
            with dest.with_suffix(".tmp").open("wb") as f:
                np.savez_compressed(f,**info)
            dest.with_suffix(".tmp").replace(dest)
            print("VERIFIED",name,len(data),flush=True)
            # Only remove a freshly downloaded, hash-checked temporary shard.
            path.unlink()


def isolate71(frame,ix,ids,forbidden):
    """Remove whole components touching pilot DOMs or incomplete source groups."""
    rows = frame.set_index("order").loc[ix]
    g = rows.group.to_numpy()
    merged = combined_groups(g,ids!="",ids[ids!=""])
    remove = np.isin(merged,merged[np.isin(ids,forbidden)])
    unavailable = frame[~frame.order.isin(ix)].group.unique()
    partial = np.isin(merged,merged[np.isin(g,unavailable)])
    take = np.flatnonzero(~(remove|partial))
    take = take[np.argsort(pd.factorize(merged[take])[0],kind="stable")]
    assert not np.intersect1d(ids[take],forbidden).size
    return take,merged,remove,partial


def package(cache,out):
    frame = pd.read_parquet(cache/"selected.parquet")
    pilot = index()
    dom = np.full(len(pilot),"",dtype="U64")
    seen = np.zeros(len(pilot),bool)
    for i in PILOT:
        data = np.load(cache/f"train-{i:03}.parquet.npz",allow_pickle=False)
        dom[data["ix"]] = data["dom"]
        seen[data["ix"]] = True
    assert np.array_equal(seen,pilot.coverage.to_numpy()==62)
    assert len(set(dom[seen])-{""})+sum(dom[seen]=="")==9472
    forbidden = np.unique(dom[dom!=""])
    chunks = [np.load(cache/(name+".npz"),allow_pickle=False) for name in NEW if (cache/(name+".npz")).exists()]
    ix,ids,x = [np.concatenate([c[k] for c in chunks]) for k in ("ix","dom","x")]
    assert len(np.unique(ix))==len(ix) and np.isfinite(x).all()
    sort = np.argsort(ix)
    ix,ids,x = ix[sort],ids[sort],x[sort]
    rows = frame.set_index("order").loc[ix]
    g = rows.group.to_numpy()
    take,merged,remove,partial = isolate71(frame,ix,ids,forbidden)
    assert len(take)>0
    out.mkdir()
    target = out/"html071.npz"
    np.savez_compressed(target,x=x[take],ix=ix[take],group=g[take],merged=merged[take],
                        y=rows.label.to_numpy()[take])
    info = dict(revision=REV,signature=signature(pilot),sha256=digest(target),
                shards=[n for n in NEW if (cache/(n+".npz")).exists()],source=len(frame),
                available=len(ix),template_excluded=int(remove.sum()),
                incomplete=int(sum(partial&~remove)),eligible=len(take),positive=int(rows.label.to_numpy()[take].sum()),
                groups=len(np.unique(merged[take])),extractor=digest(Path(web.__file__)))
    print(info,flush=True)
    (out/"html071.json").write_text(json.dumps(info,indent=2))
    (out/"dataset-metadata.json").write_text(json.dumps(dict(
        id="thomastedison/phisinglenai-html-071",title="PhisingLenAI HTML 071",
        licenses=[{"name":"CC-BY-4.0"}],
        description=f"PhreshPhish authors, https://huggingface.co/datasets/{REPO}/tree/{REV}. Static 62 training features, grouped and isolated from pilot.")))


if __name__=="__main__":
    if sys.argv[1]=="collect":
        collect(Path(sys.argv[2]),Path(sys.argv[3]))
    else:
        package(Path(sys.argv[2]),Path(sys.argv[3]))
