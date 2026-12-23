"""Label-free bridge from pilot train to original scale component IDs."""
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from .prepare_059 import index, signature, digest, REV, REPO
from .scale_extract import NEW
from .extract import CACHE
from .split_groups import KEYS, components


def build(out):
    lock = json.loads(Path("reports/scale-011.json").read_bytes())
    pilot = index()
    assert lock["revision"]==REV
    parts,offsets = [],{}
    total = 0
    for i in range(56):
        name = f"train-{i:03}.parquet"
        path = (CACHE.parent/"scale011-keys" if name in NEW else CACHE)/name
        meta = pq.read_metadata(path).metadata
        assert meta.get(b"sha",meta.get(b"source_sha256")).decode()==lock["shards"][name]
        rows = pd.read_parquet(path,columns=list(KEYS))
        offsets[name] = total
        parts.append(rows)
        total += len(rows)
    assert total==lock["counts"]["source_train"]
    frame = pd.concat(parts,ignore_index=True)
    pos = (pilot.shard.map(offsets)+pilot.row_num).to_numpy(dtype=int)
    assert np.array_equal(frame.url_hash.to_numpy()[pos],pilot.url_hash.to_numpy())
    # Components touching protected author rows were removed from 011.
    # Train-only component minima therefore match all surviving components.
    ids = components(frame)[pos].astype("<i4")
    out.mkdir()
    np.save(out/"groups070.npy",ids,allow_pickle=False)
    info = dict(revision=REV,signature=signature(pilot),sha256=digest(out/"groups070.npy"),
                n=total,shards=len(parts),pilot=len(ids),groups=len(np.unique(ids)))
    print(info,flush=True)
    (out/"groups070.json").write_text(json.dumps(info,indent=2))
    (out/"dataset-metadata.json").write_text(json.dumps(dict(
        id="thomastedison/phisinglenai-groups-070",title="PhisingLenAI Groups 070",
        licenses=[{"name":"CC-BY-4.0"}],
        description=f"PhreshPhish authors, https://huggingface.co/datasets/{REPO}/tree/{REV}. Unlabeled pilot train group indices.")))


if __name__=="__main__":
    build(Path(sys.argv[1]))
