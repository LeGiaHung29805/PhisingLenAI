"""Derive unlabeled brand disagreement flags for verified pilot train snapshots."""
import hashlib
import json
from pathlib import Path
import sys
import time
import re
import unicodedata

import numpy as np
import pyarrow.parquet as pq
import selectolax

from .prepare_059 import index, signature, digest, registry, web, REV, REPO, SPLIT


def flags(host,tree):
    root = web.domain(host)[0].split(".")[0]
    brands = set(web.BRANDS)-{root}

    def mentions(text):
        normalized = unicodedata.normalize("NFKC",text).casefold()
        return brands.intersection(re.findall(r"[^\W_]+",normalized))

    def region(selector):
        return mentions(" ".join(n.text(separator=" ",strip=True) for n in tree.css(selector)))

    logos = [img.attributes for img in tree.css("img") if "logo" in str(img.attributes).lower()]
    logo = mentions(" ".join((img.get("alt") or "")+" "+(img.get("title") or "") for img in logos))
    zones = [region("title"),region("h1"),logo,region("footer")]
    return bool(zones[0]|zones[1]),any(sum(b in z for z in zones)>=2 for b in set.union(*zones))


def build(raw,out,wait=0):
    df = index()
    info = json.loads(Path("reports/kaggle-059/dom059.json").read_bytes())
    assert signature(df)==info["signature"] and info["revision"]==REV and info["split"]==SPLIT
    ids = np.full((len(df),2),-1,dtype="i1")
    checks = registry()
    for name,subset in df.groupby("shard"):
        path = raw/name
        stop = time.monotonic()+wait
        while not path.exists() or digest(path)!=checks[name]:
            if time.monotonic()>=stop:
                raise ValueError("Missing or incomplete "+name)
            time.sleep(10)
        assert checks[name]==info["shards"][name]
        mapping = {r.row_num:r for r in subset.itertuples() if r.coverage==62}
        offset = 0
        for batch in pq.ParquetFile(path).iter_batches(batch_size=32,columns=["url","html"]):
            take = [j for j in range(len(batch)) if j+offset in mapping]
            if take:
                for j,r in zip(take,batch.take(take).to_pylist(),strict=True):
                    item = mapping[j+offset]
                    assert web.sha256(web.normalize(r["url"])[0].encode()).hexdigest()==item.url_hash
                    h = hashlib.sha256(r["html"].encode()).hexdigest()
                    assert h==item.content_hash
                    tree = web.LexborHTMLParser(r["html"])
                    ids[item.Index] = flags(web.normalize(r["url"])[1],tree)
            offset += len(batch)
        print("VERIFIED",name,len(mapping),flush=True)
    full = df.coverage.to_numpy()==62
    assert np.array_equal((ids>=0).all(axis=1),full)
    print("coverage",ids[full].sum(0))
    out.mkdir(exist_ok=False)
    path = out/"brands068.npy"
    np.save(path,ids,allow_pickle=False)
    meta = dict(revision=REV,split=SPLIT,signature=signature(df),shards=info["shards"],
                selectolax=selectolax.__version__,sha256=digest(path),extractor=digest(Path(__file__)),
                names=["heading","repeated"],counts=ids[full].sum(0).tolist())
    (out/"brands068.json").write_text(json.dumps(meta,indent=2))
    (out/"dataset-metadata.json").write_text(json.dumps(dict(
        id="thomastedison/phisinglenai-brands-068",title="PhisingLenAI Brands 068",
        licenses=[{"name":"CC-BY-4.0"}],
        description=f"PhreshPhish authors, https://huggingface.co/datasets/{REPO}/tree/{REV}. Unlabeled brand flags, pilot training only.")))


if __name__=="__main__":
    build(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 0)
