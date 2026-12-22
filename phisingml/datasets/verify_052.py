"""Verify one pinned pilot shard against the frozen train features."""
from pathlib import Path
import json
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from phisingml.datasets.import_sources import registry, digest, PILOT
from phisinglenai.features import web


def verify(path):
    src = Path("data/splits/434367634ddb/pilot")
    meta = json.loads((src/"manifest.json").read_bytes())
    assert meta["checksums"]["splits.csv"]=="080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44"
    assert digest(src/"samples.parquet")==meta["checksums"]["samples.parquet"]
    assert path.name in {f"train-{i:03}.parquet" for i in PILOT}
    sha = digest(path)
    assert sha==registry()[path.name]
    df = pd.read_parquet(src/"samples.parquet",filters=[("split","=","train"),("shard","=",path.name)])
    t = pq.read_table(path,columns=["html","url"]).take(df.row_num.to_list())
    counts = [0,0]
    for x,r in zip(df.itertuples(),t.to_pylist(),strict=True):
        _,u,h,_,v = web.extract(r["url"],r["html"])
        assert u==x.url_hash and h==x.content_hash
        np.testing.assert_array_equal(np.array(v[:x.coverage],np.float32),np.array(x.features,np.float32))
        if x.coverage==62 and v[36]==0:
            links = web.LexborHTMLParser(r["html"]).css("a[href]")
            counts[int(bool(links))] += 1
    return dict(shard=path.name,sha256=sha,rows=len(df),html=int(sum(df.coverage==62)),
                zero_without_anchor=counts[0],zero_with_anchor=counts[1])


if __name__=="__main__":
    print(json.dumps(verify(Path(sys.argv[1])),indent=2))
