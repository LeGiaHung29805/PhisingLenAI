"""Only three Boolean cohort indicators from the approved pilot train."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from .prepare_059 import index, signature, digest, REV, SPLIT


def build(out):
    df = index()
    flags = pd.read_parquet("data/splits/434367634ddb/pilot/samples.parquet",
                            filters=[("split","=","train")], columns=["shard","row_num","date","lang"])
    assert flags.reset_index(drop=True)[["shard","row_num"]].equals(df[["shard","row_num"]])
    lang = flags.lang.fillna("").str.strip()
    axes = np.column_stack((pd.to_datetime(flags.date,errors="raise",utc=True)>=pd.Timestamp("2025-06-01",tz="UTC"),
                            ~lang.isin(["","en"]),lang=="")).astype(bool)
    assert flags.date.notna().all()
    print(axes.sum(axis=0))
    out.mkdir()
    path = out/"axes066.npy"
    np.save(path,axes,allow_pickle=False)
    meta = dict(title="PhisingLenAI Axes 066",id="thomastedison/phisinglenai-axes-066",
                licenses=[dict(name="CC-BY-4.0")])
    (out/"dataset-metadata.json").write_text(json.dumps(meta))
    manifest = dict(revision=REV,split=SPLIT,signature=signature(df),sha256=digest(path),
                    counts=axes.sum(axis=0).tolist(),source=meta["id"])
    dest = Path("reports/kaggle-066/html")
    dest.mkdir(parents=True,exist_ok=True)
    (dest/"axes066.json").write_text(json.dumps(manifest,indent=2))


if __name__=="__main__":
    build(Path(sys.argv[1]))
