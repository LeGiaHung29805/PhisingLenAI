"""Feature-only diagnostics. The training index is the sole source of eligible rows."""
import hashlib
import json
from pathlib import Path
import time

import numpy as np
import pandas as pd

# CONTRACT


def checked87(name, sha):
    path, = Path("/kaggle/input").rglob(name)
    with path.open("rb") as raw:
        if hashlib.file_digest(raw, "sha256").hexdigest() != sha:
            raise ValueError("SHA mismatch "+name)
    return path


def profile87(values, groups, mask):
    z = values[mask]
    valid = np.isfinite(z)
    active = valid & (z != 0)
    unique = np.unique(z[valid])
    g, cnt = np.unique(groups[mask][active], return_counts=True)
    return dict(rows=len(z), available=int(valid.sum()), levels=len(unique),
                active=int(active.sum()), active_groups=len(g), groups=len(np.unique(groups[mask])),
                top_group=int(cnt.max()) if len(cnt) else 0,
                rate=float(active.sum()/valid.sum()) if valid.any() else None,
                dominant=float(cnt.max()/active.sum()) if len(cnt) else None)


def overlap87(fields, base, full, ids):
    """Observed equality on common rows is weaker than formula equivalence."""
    rows = []
    for j, key in enumerate(ids):
        v = fields[full, j]
        b = base[full]
        for col in range(b.shape[1]):
            if np.array_equal(v, b[:, col]):
                rows.append(dict(fid=key, target="B"+str(col), n=len(v), levels=len(np.unique(v))))
        for other in range(j):
            if np.array_equal(v, fields[full, other]):
                rows.append(dict(fid=key, target="F"+str(ids[other]), n=len(v), levels=len(np.unique(v))))
    return rows


def verify87(frame, fields, info):
    full = frame.coverage.to_numpy() == 62
    assert len(frame) == 10889 and full.sum() == 10787 and frame.group_id.nunique() == 9169
    assert list(fields.shape) == info["shape"] == [10889, 67] and fields.dtype == np.dtype("<f4")
    assert np.isfinite(fields[:, :44]).all() and np.isfinite(fields[full]).all()
    assert np.isnan(fields[~full, 44:]).all()
    assert bind87(frame.group_id, frame.coverage, frame.features, fields) == info["join"]
    assert signature(frame) == info["signature"]
    base = np.full((len(fields), 62), np.nan, dtype=np.float32)
    base[:, :28] = np.stack([v[:28] for v in frame.features])
    base[full] = np.stack(frame.loc[full, "features"])
    for key, col in [(11,0),(21,8),(28,5),(32,21),(35,17),(38,20),(48,30)]:
        assert np.array_equal(fields[:, info["ids"].index(key)], base[:,col], equal_nan=True)
    return base, full


def run87():
    start = time.monotonic()
    assert __debug__
    print("LOCK", COMMIT, INFO["join"], INFO["shape"], "fit=0", flush=True)
    df = pd.read_parquet(checked87("phresh005.parquet", BASE_SHA), filters=[("split", "=", "train")],
                         columns=["group_id","coverage","features"])
    data = np.load(checked87("fields087.npy", INFO["sha256"]), allow_pickle=False)
    base, full = verify87(df, data, INFO)
    # The expanded view lives in memory. No updated model, row data or IDs are exported.
    joined = np.column_stack([base, data])
    assert joined.shape == (10889,129)
    parts = partitions65(full, base[full])
    bridge = np.load(checked87("groups070.npy", BRIDGE["sha256"]), allow_pickle=False)
    g = combined_groups(df.group_id.to_numpy(), full, parts["dom"])
    g = combined_groups(g, np.ones(len(g), bool), bridge)
    assert len(np.unique(g)) == 8321
    axes = np.load(checked87("axes066.npy", AXES["sha256"]), allow_pickle=False)
    assert axes.shape == (len(g), 3) and axes.dtype == bool and axes.sum(0).tolist() == AXES["counts"]
    late, other, unknown = axes.T
    https, path = base[:,21] == 1, base[:,3] > 1
    masks = dict(all=np.ones(len(g), bool), html=full, no_html=~full,
                 early=~late, late=late, en=~(other | unknown), other=other, unknown=unknown,
                 http_root=~https & ~path, http_path=~https & path,
                 https_root=https & ~path, https_path=https & path)
    assert [int((full & masks[k]).sum()) for k in ("http_root","http_path","https_root","https_path")] == [
        748,335,2666,7038]
    ids = INFO["ids"]
    rows = [dict(fid=key, subset=k, **profile87(joined[:,62+j],g,m))
            for j, key in enumerate(ids) for k,m in masks.items()]
    overlap = overlap87(data, base, full, ids)
    pd.DataFrame(rows).to_csv("coverage.csv", index=False)
    pd.DataFrame(overlap).to_csv("equality.csv", index=False)
    result = dict(spec="30b94db", code=COMMIT, device="CPU", fits=0, epochs=None, info=INFO,
                  base_sha=BASE_SHA, axes=AXES["sha256"], groups_sha=BRIDGE["sha256"],
                  templates=PARTITIONS["sha256"], rows=len(g), groups=len(np.unique(g)),
                  html=int(full.sum()), attached=len(ids), fields=joined.shape[1],
                  numpy=np.__version__, pandas=pd.__version__, seconds=time.monotonic()-start)
    Path("config087.json").write_text(json.dumps(result, indent=2))
    print("BOUND", result["rows"], result["groups"], result["html"], result["attached"],
          "DONE", result["seconds"], flush=True)
