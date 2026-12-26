"""Recompute 065 DOM keys on the original pilot train rows, without labels."""
import json
from pathlib import Path
import sys

import pandas as pd
import pyarrow.parquet as pq
from .prepare_065 import skeleton, web, signature, digest


def pilot(raw,base):
    meta = json.loads(Path("reports/kaggle-065/templates065.json").read_bytes())
    file = base/"data/splits/434367634ddb/pilot/samples.parquet"
    df = pd.read_parquet(file,filters=[("split","=","train")],
                         columns=["shard","row_num","group_id","coverage","features","content_hash"])
    assert signature(df)==meta["signature"]
    keys = set()
    small = 0
    for name,sub in df[df.coverage==62].groupby("shard"):
        path = raw/name
        assert digest(path)==meta["shards"][name]
        rows = dict(zip(sub.row_num,sub.content_hash))
        offset = 0
        for batch in pq.ParquetFile(path).iter_batches(batch_size=32,columns=["html"]):
            for i in range(len(batch)):
                if offset+i in rows:
                    html = batch[0][i].as_py()
                    assert web.sha256(html.encode()).hexdigest()==rows.pop(offset+i)
                    dom,n = skeleton(web.LexborHTMLParser(html))
                    if n>=20:
                        keys.add(dom)
                    else:
                        small += 1
            offset += len(batch)
        assert not rows
        print("Verified pilot",name,len(sub),flush=True)
    assert len(keys)+small==9472
    (raw/"pilot.dom").write_text("\n".join(sorted(keys)))


if __name__=="__main__":
    pilot(Path(sys.argv[1]),Path(sys.argv[2]))
