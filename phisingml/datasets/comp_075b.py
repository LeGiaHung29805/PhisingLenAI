"""Offline CompPhish v5 processing. Only static text from verified archives."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.sparse import save_npz

from . import content_073
from .audit_017 import HASHES,phishvn,rmit,uci
from .extract import CACHE
from .import_sources import digest
from .prepare_065 import skeleton,web
from .split_groups import components,KEYS
from phisingml.training.b1_020 import canonical,encode,policy_sha

SOURCE = {
    "Mapping_File.xlsx":"e6dda6a21d925f8aba36090f295b08e9808a5dfe8dd3276bf8cd82022855f14a",
    "Readme.docx":"b6bb0dcec059a5fa0e01a380c711ea5d27d2577727f3d407a0012276a72b9083",
    "All_HTML.zip":"12440e4f911fabf4ec2c712ae014cb43e638e9a6adc6c7c6a506a8a7df24fcf7",
}


def mapping(root):
    for name,sha in SOURCE.items():
        assert digest(root/name)==sha
    with ZipFile(root/"Mapping_File.xlsx") as book:
        strings = ["".join(q.text or "" for q in item.findall(".//{*}t"))
                   for item in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        def cell(c):
            v = c.findtext("{*}v")
            return strings[int(v)] if c.get("t")=="s" else v
        rows = [[cell(c) for c in row] for row in ET.fromstring(
            book.read("xl/worksheets/sheet1.xml")).findall(".//{*}row")]
    assert rows.pop(0)==["serial_number","url","label"]
    assert len({i for i,_,_ in rows})==len(rows)==15358
    assert Counter(y for _,_,y in rows)=={"1":7204,"0":8154}
    with ZipFile(root/"All_HTML.zip") as z:
        assert sorted(q.filename for q in z.infolist() if not q.is_dir())==sorted(
            f"All_HTML/{i}.txt" for i,_,_ in rows)
    return [(root,i,url,int(y)) for i,url,y in rows]


@lru_cache(1)
def archive(root):
    return ZipFile(root/"All_HTML.zip")


def convert(args):
    root,i,url,y = args
    u = canonical(url)
    raw = archive(root).read(f"All_HTML/{i}.txt")
    html = raw.decode("utf-8",errors="replace")
    domain,_,h,cluster,x = web.extract(url,html)
    dom = ""
    z = []
    if len(x)==62:
        template,tags = skeleton(web.LexborHTMLParser(html))
        if tags>=20:
            dom = template
        z = content_073.extract(url,html)
    return dict(serial=int(i),url=url,label=y,domain=domain,cluster=cluster,content_hash=h,
                snapshot_id=dom,url_hash=sha256(u.encode()).hexdigest(),x=list(map(float,x)),z=list(map(float,z)),
                full=len(x)==62,decode_error="\ufffd" in html,scheme=u.split(":")[0])


def extract(root):
    rows = mapping(root)
    with ProcessPoolExecutor(4) as pool:
        data = []
        for row in pool.map(convert,rows,chunksize=32):
            data.append(row)
            if len(data)%2000==0:
                print("Extracted",len(data),flush=True)
    df = pd.DataFrame(data)
    print(df.groupby(["label","scheme"]).agg({"full":["size","sum"],"decode_error":"sum"}))
    df.to_parquet(root/"static.parquet",index=False)


if __name__=="__main__" and sys.argv[1]=="extract":
    extract(Path(sys.argv[2]))


def prior(root,base):
    from phisingml.training.vietnam_development import neutral_url
    lock = json.loads(Path("reports/scale-011.json").read_bytes())
    assert digest(Path(web.__file__))==lock["extractor"]
    domain,urls,hashes,clusters = set(),set(),set(),set()
    total = 0
    for i in range(56):
        name = f"train-{i:03}.parquet"
        path = base/CACHE/name
        if not path.exists():
            path = base/CACHE.parent/"scale011-keys"/name
        meta = pq.read_schema(path).metadata
        assert meta.get(b"sha",meta.get(b"source_sha256")).decode()==lock["shards"][name]
        data = pq.read_table(path,columns=["domain","url_hash","content_hash","cluster"])
        for col,seen in zip(data.columns,[domain,urls,hashes,clusters]):
            seen.update(col.to_pylist())
        total += len(data)
    assert total==498255
    for file,sha in HASHES.items():
        assert digest(root/file)==sha
    vn,_ = phishvn(root/"phishvn.zip")
    for file in ["vietnam_hard_negatives.json","vietnam_hard_negatives_extra.json"]:
        vn.update(neutral_url(row["url"])[1] for row in json.loads(Path(__file__).with_name(file).read_bytes()))
    observed = set()
    for reader,name in [(rmit,"rmit.xlsx"),(uci,"uci.zip")]:
        for url,_ in reader(root/name):
            try:
                observed.add(web.domain(web.normalize(url)[1])[0])
            except (UnicodeError,ValueError):
                continue
    dom = set((root/"pilot.dom").read_text().splitlines())
    return {"phresh":domain,"vn":vn,"external":observed,"url":urls,"hash":hashes,"cluster":clusters,"dom":dom}


def isolate(df,prior):
    # snapshot_id carries the structural key here, alongside exact content and text cluster.
    df = df.sort_values("serial").reset_index(drop=True).copy()
    df["group"] = components(df)
    reasons = {}
    for name,col in zip(["phresh","vn","external","url","hash","cluster","dom"],
                        ["domain","domain","domain","url_hash","content_hash","cluster","snapshot_id"]):
        reasons[name] = df[col].ne("") & df[col].isin(prior[name])
    conflict = np.zeros(len(df),bool)
    for key in ("url_hash","content_hash"):
        conflict |= df[key].ne("") & df.groupby(key).label.transform("nunique").gt(1)
    reasons["conflict"] = conflict
    reasons["decode"] = df.decode_error
    direct = np.logical_or.reduce(list(reasons.values()))
    reject = df.group.isin(df.group[direct])
    keep = df[~reject].copy()
    before = len(keep)
    for key in ("url_hash","content_hash"):
        keep = keep[~(keep[key].ne("")&keep.duplicated(key))]
    assert not set(keep.group)&set(df.group[direct])
    assert keep.url_hash.is_unique and keep.loc[keep.content_hash.ne(""),"content_hash"].is_unique
    return keep,dict(direct={k:int(v.sum()) for k,v in reasons.items()},union=int(direct.sum()),
                     linked=int(reject.sum()-direct.sum()),duplicates=before-len(keep))


def package(root,base,out):
    df = pd.read_parquet(root/"static.parquet")
    assert len(df)==15358 and df.serial.is_unique
    refs = prior(root,base)
    keep,info = isolate(df,refs)
    print(info,flush=True)
    print(keep.groupby(["label","scheme"]).full.agg(["size","sum"]),flush=True)
    assert keep[keep.full].label.nunique()==2
    assert len(keep)+info["union"]+info["linked"]+info["duplicates"]==len(df)
    text,a = encode(keep.url)
    full = keep.full.to_numpy()
    x = np.stack(keep.x[full]).astype(np.float32)
    z = np.stack(keep.z[full]).astype(np.float32)
    assert x.shape==(full.sum(),62) and z.shape==(full.sum(),21)
    assert np.isfinite(a).all() and np.isfinite(x).all() and np.isfinite(z).all()
    out.mkdir(exist_ok=True)
    save_npz(out/"comptext.npz",text)
    y = keep.label.to_numpy(dtype=np.int8)
    g = pd.factorize(keep.group)[0]
    np.savez_compressed(out/"comp075.npz",a=a,x=x,z=z,full=full,y=y,g=g)
    def summary(mask):
        return dict(n=int(mask.sum()),positive=int(y[mask].sum()),groups=len(np.unique(g[mask])),
                    domains=int(keep.domain[mask].nunique()))
    info.update(source=SOURCE,prior=HASHES,reference_sizes={k:len(v) for k,v in refs.items()},
                extractor=digest(Path(web.__file__)),policy_sha=policy_sha(),
                context_sha=sha256((Path(content_073.__file__).read_text(encoding='utf8').rstrip("\n")+"\r\n").encode()).hexdigest(),
                all=summary(np.ones(len(y),bool)),full=summary(full),
                selected_id_sha=sha256(keep.serial.to_numpy(dtype="<i8").tobytes()).hexdigest(),
                files={p.name:digest(p) for p in out.glob("*.npz")})
    assert info["context_sha"]==json.loads(Path("reports/kaggle-073/context073.json").read_bytes())["extractor"]
    (out/"comp075.json").write_text(json.dumps(info,indent=2))
    (out/"dataset-metadata.json").write_text(json.dumps(dict(
        id="thomastedison/phisinglenai-comp-075b",title="PhisingLenAI Comp 075B",
        licenses=[{"name":"CC-BY-4.0"}],
        description="Richa Goenka, CompPhish v5, https://doi.org/10.17632/fmbs4kp9wz.5 (CC BY 4.0). Deduplicated subset with derived numeric features and labels for external evaluation only.")))


if __name__=="__main__" and sys.argv[1]=="package":
    package(*map(Path,sys.argv[2:]))
