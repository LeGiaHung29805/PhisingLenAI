"""Pack label-free fields from allowlisted training snapshots only."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pyarrow.parquet as pq
import selectolax

from . import features_087 as ext
from .prepare_086 import training_index
from .prepare_059 import digest, web, REPO, REV


def bind87(groups, coverage, features, values):
    result = hashlib.sha256()
    for g, n, base, fields in zip(groups, coverage, features, values, strict=True):
        result.update(np.asarray([g, n], dtype="<i8").tobytes())
        result.update(np.asarray(base, dtype="<f4").tobytes())
        result.update(np.asarray(fields, dtype="<f4").tobytes())
    return result.hexdigest()


def snapshot(row, item):
    url, html = item["url"], item["html"] or ""
    assert row.snapshot_id == item["sha256"]
    assert row.url_hash == hashlib.sha256(web.normalize(url)[0].encode()).hexdigest()
    assert row.content_hash == (hashlib.sha256(html.encode()).hexdigest() if html.strip() else "")
    if row.coverage == 62:
        assert row.features[28] == len(html.encode())
    result = ext.measure(url, html if row.coverage == 62 else None)
    assert tuple(result) == (ext.IDS if row.coverage == 62 else ext.URL_IDS)
    for f, column in [(11,0),(21,8),(28,5),(32,21),(35,17),(38,20),(48,30)]:
        if f in result:
            assert np.float32(result[f]) == np.float32(row.features[column]), f
    return list(result.values())


def build(root, raw, out):
    assert __debug__ and not out.exists()
    ref = json.loads(Path("reports/kaggle-059/dom059.json").read_bytes())
    frame = training_index(root, ref)
    data = np.full((len(frame), len(ext.IDS)), np.nan, dtype="<f4")
    for name, subset in frame.groupby("shard"):
        path = raw/name
        assert not path.is_symlink() and digest(path) == ref["shards"][name]
        index = {row.row_num:row for row in subset.itertuples()}
        offset = 0
        for batch in pq.ParquetFile(path).iter_batches(batch_size=32, columns=["sha256","url","html"]):
            take = [j for j in range(len(batch)) if offset+j in index]
            if take:
                for j, item in zip(take, batch.take(take).to_pylist(), strict=True):
                    row = index.pop(j+offset)
                    assert np.isnan(data[row.Index]).all()
                    values = snapshot(row, item)
                    data[row.Index, :len(values)] = values
            offset += len(batch)
        assert not index
        print("BOUND", name, len(subset), flush=True)
    full = frame.coverage.to_numpy() == 62
    assert np.isfinite(data[full]).all() and np.isfinite(data[:, :len(ext.URL_IDS)]).all()
    assert np.isnan(data[~full, len(ext.URL_IDS):]).all()
    proof = bind87(frame.group_id, frame.coverage, frame.features, data)
    out.mkdir()
    path = out/"fields087.npy"
    np.save(path, data, allow_pickle=False)
    manifest = {k:ref[k] for k in ("revision","split","signature","shards")}
    manifest.update(join=proof, ids=ext.IDS, shape=list(data.shape), sha256=digest(path),
                    extractor=digest(Path(ext.__file__)), packager=digest(Path(__file__)),
                    web=digest(Path(web.__file__)), parser=selectolax.__version__,
                    source="thomastedison/phisinglenai-fields-087")
    (out/"fields087.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (out/"dataset-metadata.json").write_text(json.dumps(dict(
        id=manifest["source"], title="PhisingLenAI Fields 087", licenses=[dict(name="CC-BY-4.0")],
        description=f"PhreshPhish authors, https://huggingface.co/datasets/{REPO}/tree/{REV}. "
                    "Pilot train only. Local static measurements inspired by the CompPhish "
                    "dictionary (Richa Goenka, DOI 10.17632/fmbs4kp9wz.5). No CompPhish records.")))
    print("PACKED", path.stat().st_size, proof)


if __name__ == "__main__":
    build(*(Path(v) for v in sys.argv[1:4]))
