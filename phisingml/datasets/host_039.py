"""Rebuild only 005 training rows. Export no URLs, domain names or labels."""
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import sys
from zipfile import ZipFile
from urllib.parse import urlsplit

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.sparse import save_npz
from sklearn.feature_extraction.text import HashingVectorizer

from phisinglenai.features.web import domain, url_features
from phisingml.datasets.audit_017 import CACHE, HASHES, digest
from phisingml.datasets.import_sources import shards
from phisingml.datasets.split_groups import components, KEYS
from phisingml.datasets.patch_020 import fingerprints
from phisingml.training.b1_vietnam_comparison import group_folds, neutral_url, vector
from phisingml.training.b1_candidates import url_text
from phisingml.training.b1_026 import channels

COLS = [1,2,6,9,14,18,20,25,27]


def vn_train(archive):
    assert digest(archive)==HASHES["phishvn.zip"]
    meta = json.loads(Path("data/splits/434367634ddb/pilot/manifest.json").read_bytes())
    known = set()
    for name in meta["hashes"]:
        known.update(pd.read_parquet(CACHE/name,columns=["domain"]).domain)
    records = {}
    with ZipFile(archive) as z:
        with z.open("data/splits/url_train.csv") as f:
            for row in csv.DictReader(io.TextIOWrapper(f,encoding="utf-8-sig")):
                assert row["split"]=="train"
                if row["tier"] not in ("gold","silver") or row["is_llm"].lower() in ("1","true"):
                    continue
                if row["label"] not in ("phishing","benign"):
                    continue
                try:
                    url,group = neutral_url(row["url"])
                except ValueError:
                    continue
                if group not in known:
                    records.setdefault(url,set()).add((group,int(row["label"]=="phishing")))
    rows = [(url,*next(iter(values))) for url,values in sorted(records.items()) if len(values)==1]
    frame = pd.DataFrame(rows,columns=["url","group","label"])
    print("pool",len(frame),flush=True)
    assert len(frame)==12422
    held = np.concatenate(group_folds(frame)[:2])
    train = frame.drop(held)
    assert len(train)==7452 and train.label.sum()==1228 and train.group.nunique()==4918
    return train


def reference():
    lock = json.loads(Path("reports/scale-011.json").read_bytes())
    parts = []
    for name in shards(True):
        path = CACHE/name
        if not path.exists():
            path = CACHE.parent/"scale011-keys"/name
        meta = pq.ParquetFile(path).schema_arrow.metadata
        assert meta.get(b"sha",meta.get(b"source_sha256")).decode()==lock["shards"][name]
        parts.append(pd.read_parquet(path,columns=list(KEYS)))
    frame = pd.concat(parts,ignore_index=True)
    frame["group"] = components(frame)
    frame = frame[frame.domain.ne("")]
    assert frame.domain.nunique()==185810
    return dict(zip(frame.domain,frame.group))


def package(archive,out):
    train = vn_train(archive)
    ref = reference()
    host = [urlsplit(u).hostname for u in train.url]
    assert [domain(h)[0] for h in host]==train.group.tolist()
    counts = channels(train.url)[:,:2**20].tocsr()
    counts.sort_indices()
    full = HashingVectorizer(analyzer="char",ngram_range=(2,5),n_features=2**21,
                             alternate_sign=False,norm=None,dtype=np.float32).transform(map(url_text,train.url))
    numeric = np.stack([vector(u) for u in train.url])
    common = np.stack([np.asarray(url_features(u),np.float32)[COLS] for u in train.url])
    keys = np.array(list(fingerprints(full,numeric)),dtype="S64")
    out.mkdir(exist_ok=False)
    np.savez_compressed(out/"link039.npz",keys=keys,features=common,
                        domain=train.groupby("group").ngroup().to_numpy(),
                        hostname=pd.factorize(np.asarray(host))[0],reference=train.group.map(ref).fillna(-1).to_numpy(dtype=int))
    save_npz(out/"vn039.npz",counts)
    manifest = dict(archive=digest(archive),reference_domains=len(ref),columns=COLS,
                    files={p.name:digest(p) for p in sorted(out.glob("*.npz"))})
    Path("reports/host-039.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print(manifest,flush=True)
    (out/"dataset-metadata.json").write_text(json.dumps(dict(
        id="thomastedison/phisinglenai-host-039",title="PhisingLenAI Host 039",
        licenses=[{"name":"CC-BY-4.0"}],description="Thai Nguyen Vu, PhishVN v4 doi:10.17632/b97hxbxtpd.4 and PhreshPhish authors, phreshphish/phreshphish. Derived train-only hashed host counts, numeric features and exclusion keys.")))


if __name__=="__main__":
    package(Path(sys.argv[1]),Path(sys.argv[2]))
