"""Stage hashed host/path counts for the two existing Kaggle development sets."""
import json
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from scipy.sparse import save_npz
from sklearn.feature_extraction.text import HashingVectorizer

from phisingml.datasets import import_sources as sources
from phisingml.datasets.kaggle_vn import URL, development, group_folds
from phisingml.training import b1_candidates as b1
from phisingml.training.train_baselines import load, digest


def export(out, name, urls, groups, splits, labels):
    counts = HashingVectorizer(analyzer="char", ngram_range=(2, 5), n_features=2**21,
                               norm=None, alternate_sign=False, dtype=np.float32)
    save_npz(out/f"{name}.npz", counts.transform(map(b1.url_text, urls)))
    np.savez_compressed(out/f"{name}-keys.npz", groups=np.asarray(groups, dtype=str),
                        splits=np.asarray(splits, dtype=str), labels=np.asarray(labels, dtype=int))


def package(out, owner):
    out.mkdir(exist_ok=False)
    meta, dev, _ = load(Path("data/splits/434367634ddb/pilot"))
    assert meta["checksums"]["splits.csv"] == "080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44"
    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp)/"vn.zip"
        sources.download(URL, archive)
        frame, _, _ = development(archive, Path("artifacts/runs/baseline-20261220T104943Z"))
        pool = np.flatnonzero(frame.part.eq("train"))
        splits = frame.part.replace({"val": "challenge"})
        for name, ix in zip(("calibration", "operating"), group_folds(frame.iloc[pool])[:2]):
            splits.loc[pool[ix]] = name
        export(out, "vn", frame.url, frame.groupby("group").ngroup(), splits, frame.label)
        sources.RAW = b1.RAW = Path(tmp)
        jobs = [(n, meta["hashes"][n]) for n in dev.shard.unique()]
        assert len(jobs) == 6 and all(n.startswith("train-") for n, _ in jobs)
        with ThreadPoolExecutor(3) as pool:
            list(pool.map(sources.fetch, jobs))
        export(out, "intl", b1.urls_from_shards(dev, meta["hashes"]), dev.group_id, dev.split, dev.label)
    hashes = {f.name: digest(f) for f in out.glob("*.npz")}
    print(hashes)
    (out/"dataset-metadata.json").write_text(json.dumps(dict(
        id=owner+"/phisinglenai-lexical-006", title="PhisingLenAI Lexical 006",
        licenses=[{"name":"CC-BY-4.0"}], description="Hashed character counts from PhreshPhish authors https://huggingface.co/datasets/phreshphish/phreshphish and Thai Nguyen Vu https://doi.org/10.17632/b97hxbxtpd.4. Development only.")))


if __name__ == "__main__":
    package(Path(sys.argv[1]), sys.argv[2])
