"""Build a private, label-free pilot-train sidecar of static DOM measures."""
import argparse
import hashlib
import json
from pathlib import Path
import time

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import selectolax
import tldextract

from phisinglenai.features import web
from phisingml.datasets import dom_059 as dom
from phisingml.datasets.import_sources import registry, digest, PILOT, REPO, REV

SPLIT = "080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44"


def index():
    src = Path("data/splits/434367634ddb/pilot")
    meta = json.loads((src/"manifest.json").read_bytes())
    assert meta["revision"]==REV and meta["source"]==REPO and meta["license_status"]=="APPROVED"
    assert meta["checksums"]["splits.csv"]==SPLIT and digest(src/"splits.csv")==SPLIT
    assert digest(src/"samples.parquet")==meta["checksums"]["samples.parquet"]
    assert digest(Path(web.__file__))==meta["extractor"]
    assert digest(Path(tldextract.__file__).parent/".tld_set_snapshot")==meta["psl"]
    df = pd.read_parquet(src/"samples.parquet",filters=[("split","=","train")],
                         columns=["shard","row_num","url_hash","content_hash","coverage","features","group_id"])
    assert len(df)==10889 and df.group_id.nunique()==9169 and sum(df.coverage==62)==10787
    assert set(df.shard)=={f"train-{i:03}.parquet" for i in PILOT}
    assert not df.duplicated(["shard","row_num"]).any()
    return df.reset_index(drop=True)


def signature(df):
    h = hashlib.sha256()
    for row in df.itertuples():
        h.update(np.asarray([row.group_id,row.coverage],dtype="<i8").tobytes())
        h.update(np.asarray(row.features,dtype="<f4").tobytes())
    return h.hexdigest()


def process(path,subset,expected):
    assert digest(path)==expected
    mapping = {row.row_num:row for row in subset.itertuples()}
    indices,values = [],[]
    offset = 0
    for batch in pq.ParquetFile(path).iter_batches(batch_size=32,columns=["url","html"]):
        take = [j for j in range(len(batch)) if j+offset in mapping]
        if take:
            for j,r in zip(take,batch.take(take).to_pylist(),strict=True):
                item = mapping[j+offset]
                assert web.sha256(web.normalize(r["url"])[0].encode()).hexdigest()==item.url_hash
                if item.coverage!=62:
                    continue
                assert web.sha256(r["html"].encode()).hexdigest()==item.content_hash
                assert item.features[28]==len(r["html"].encode())
                values.append(dom.extract(r["url"],r["html"]))
                indices.append(item.Index)
        offset += len(batch)
    assert len(indices)==sum(subset.coverage==62)
    return indices,values


def build(raw,out,wait):
    started = time.monotonic()
    df = index()
    checks = registry()
    features = np.full((len(df),len(dom.NAMES)),np.nan,np.float32)
    hashes = {}
    for name,subset in df.groupby("shard"):
        path = raw/name
        until = time.monotonic()+wait
        while not path.exists() or digest(path)!=checks[name]:
            if time.monotonic()>=until:
                raise ValueError("Missing or incomplete "+name)
            time.sleep(10)
        ix,v = process(path,subset,checks[name])
        features[ix] = v
        hashes[name] = checks[name]
        print("VERIFIED",name,len(subset),len(ix),flush=True)
    full = df.coverage.to_numpy()==62
    assert np.isfinite(features[full]).all() and np.isnan(features[~full]).all()
    out.mkdir(exist_ok=False)
    data = out/"dom059.npz"
    np.savez_compressed(data,values=features)
    info = dict(revision=REV,split=SPLIT,shards=hashes,signature=signature(df),
                names=dom.NAMES,extractor=digest(Path(dom.__file__)),sha256=digest(data),
                selectolax=selectolax.__version__,tldextract=tldextract.__version__,
                seconds=time.monotonic()-started)
    (out/"dom059.json").write_text(json.dumps(info,indent=2))
    (out/"dataset-metadata.json").write_text(json.dumps(dict(
        id="thomastedison/phisinglenai-dom-059",title="PhisingLenAI DOM 059",
        licenses=[{"name":"CC-BY-4.0"}],
        description=f"PhreshPhish authors, https://huggingface.co/datasets/{REPO}/tree/{REV}. Derived static DOM measures on pilot training rows only.")))
    print("DONE",data.stat().st_size,flush=True)


if __name__=="__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("raw",type=Path)
    cli.add_argument("output",type=Path)
    cli.add_argument("--wait",type=int,default=0)
    args = cli.parse_args()
    build(args.raw,args.output,args.wait)
