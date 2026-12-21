"""Offline source screening. Aggregate outputs only."""
import hashlib
import json
import re
from itertools import combinations
from pathlib import Path
from urllib.parse import urlsplit,urlunsplit

from collections import Counter
from functools import lru_cache
from ipaddress import ip_address
from math import log2
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import HashingVectorizer
try:
    from rapidfuzz.distance.Levenshtein import distance
except ImportError:
    def distance(a,b):
        prev = list(range(len(b)+1))
        for i,u in enumerate(a,1):
            row = [i]
            for j,v in enumerate(b,1):
                row.append(min(row[-1]+1,prev[j]+1,prev[j-1]+(u!=v)))
            prev = row
        return prev[-1]


# STATIC_HELPERS
FILES = {"pak3k8":"scamshield_vn_public.csv","ltngphqu":"vietnam_whitelist_tranco.csv",
         "dhrubangtalukdar":"phishing_url_dataset_unique.csv","victusadi":"phishing_features.csv",
         "peyamowar":"phishing_and_benign_websites.csv","daddychillonkaggle":"cafef.json"}


def parsed(value):
    try:
        url,host = normalize(value)
        p = urlsplit(url)
        if not p.path:
            url = urlunsplit(p._replace(path="/"))
        return url,host
    except (ValueError,UnicodeError):
        return "",""


def urls(obj):
    if isinstance(obj,str):
        if obj.startswith(("http://","https://")):
            yield obj
    elif isinstance(obj,list):
        for value in obj:
            yield from urls(value)
    elif isinstance(obj,dict):
        for key,value in obj.items():
            yield from urls(key)
            yield from urls(value)


def load(owner,path):
    if owner=="daddychillonkaggle":
        raw = path.read_text(encoding="utf-8-sig")
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            data = [json.loads(line) for line in raw.splitlines() if line.strip()]
        strings = list(urls(data))
        print("JSON_COUNTS",path.name,len(data),len(strings),flush=True)
        return pd.DataFrame({"url":strings})
    return pd.read_csv(path,dtype=str,keep_default_na=False,encoding="utf-8-sig",sep=None,engine="python")


def screen(owner,df):
    df.columns = [str(x).strip().lower() for x in df.columns]
    scores = {k:int(df[k].str.match(r"(?i)^\s*https?://").sum()) for k in df}
    col = max(scores,key=scores.get)
    if not scores[col]:
        col = next((x for x in ("domain","url","website","host") if x in df),col)
    label = next((x for x in ("label","is_scam","status","type","class","target","result","category")
                  if x in df and df[x].nunique()<=30),None)
    if owner in ("ltngphqu","daddychillonkaggle"):
        label = None
    values = df[col].str.strip()
    pair = [parsed(x) for x in values]
    out = pd.DataFrame(pair,columns=["url","host"])
    if owner=="ltngphqu":
        out["host"] = [host or (v.lower() if re.fullmatch(r"[A-Za-z0-9.-]+\.[A-Za-z]+",v) else "")
                       for v,host in zip(values,out.host)]
    out["missing"] = values.eq("")
    out["label"] = df[label].str.strip() if label else "unlabelled"
    out["source"] = "all"
    if owner=="dhrubangtalukdar" and "source" in df:
        out["source"] = df.source.str.lower().where(df.source.str.lower().isin(["urlhaus","tranco","openphish"]),"other")
    print(owner,"schema",[x for x in df if re.fullmatch("[a-z0-9_ ]{1,48}",x)],"selected",col,label,flush=True)
    return out


def domain(host):
    try:
        ip_address(host)
        return host,"",True
    except ValueError:
        d = registered(host)
        return d,host[:-(len(d)+1)],False


def main():
    global registered
    import ctypes
    import ctypes.util
    lib = ctypes.util.find_library("psl")
    if lib:
        psl = ctypes.CDLL(lib)
        psl.psl_builtin.restype = ctypes.c_void_p
        ctx = psl.psl_builtin()
        fn = psl.psl_registrable_domain
        fn.argtypes = [ctypes.c_void_p,ctypes.c_char_p]
        fn.restype = ctypes.c_char_p
        def registered(h):
            return (fn(ctx,h.encode()) or h.encode()).decode() if h else ""
    else:
        import tldextract
        get = tldextract.TLDExtract(cache_dir=None,suffix_list_urls=())
        def registered(h):
            return get(h).registered_domain or h
    print("domain parser",lib or "offline tldextract",flush=True)
    files,summary,by,sets = [],[],[],{}
    labels = {}
    oldfile, = Path("/kaggle/input").rglob("source024.npz")
    assert hashlib.sha256(oldfile.read_bytes()).hexdigest()==SOURCE["sha256"]
    with np.load(oldfile) as data:
        previous = set(data["keys"].astype(str))
    vector = HashingVectorizer(analyzer="char",ngram_range=(2,5),n_features=2**21,
                               alternate_sign=False,norm=None,dtype=np.float32)
    for owner,name in FILES.items():
        path, = Path("/kaggle/input").rglob(name)
        paths = sorted(path.parent.glob("*.json")) if owner=="daddychillonkaggle" else [path]
        for p in paths:
            files.append(dict(owner=owner,file=p.name,size=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
            assert files[-1]["sha256"]==HASHES[p.name]
        frame = pd.concat([load(owner,p) for p in paths],ignore_index=True)
        if owner=="pak3k8":
            print("SCAM_FLAGS",frame.groupby(["label","training_ready","human_reviewed","synthetic"]).size().to_dict(),flush=True)
            print("SCAM_DATES",pd.to_datetime(frame.first_seen,errors="coerce",utc=True).agg(["min","max"]).to_dict())
        d = screen(owner,frame)
        d["domain"] = d.host.map(registered)
        d["valid"] = d.url.ne("")
        d["vn"] = d.host.str.endswith(".vn")
        d["risky"] = d.host.str.split(".").str[-1].isin(RISK)
        d["query"] = d.url.str.contains("?",regex=False)
        root = d.url.map(lambda u:urlsplit(u).path=="/")
        d["http_root"] = root & d.url.str.startswith("http:")
        d["https_other"] = ~root & d.url.str.startswith("https:")
        good = d[d.valid]
        sets[owner] = (set(good.url),set(d.domain)-{""})
        labels[owner] = {u:int(l) for u,l in zip(good.url,good.label.str.lower().map(
            {"benign":0,"phishing":1,"phishing_url":1,"1":1,"0":0})) if pd.notna(l)}
        overlap024 = skipped = 0
        distinct = sorted(sets[owner][0])
        for i in range(0,len(distinct),2500):
            features,words = [],[]
            for u in distinct[i:i+2500]:
                try:
                    v = url_features(u)
                    p = urlsplit(u)
                except (UnicodeError,ValueError):
                    skipped += 1
                    continue
                features.append(v)
                words.append(p.hostname+" "+p.path)
            if words:
                x = vector.transform(words)
                overlap024 += sum(key in previous for key in fingerprints(x,np.asarray(features,dtype=np.float32)))
        counts = good.groupby("url").label.nunique()
        summary.append(dict(owner=owner,hits024=overlap024,skipped=skipped,rows=len(d),missing=int(d.missing.sum()),valid=len(good),
                           distinct=len(counts),duplicates=len(good)-len(counts),conflicts=int((counts>1).sum()),
                           domains=len(sets[owner][1]),vn=int(d.vn.sum()),missing_label=int(d.label.eq("").sum())))
        for (label,source),s in d.groupby(["label","source"]):
            safe = label if re.fullmatch("[a-zA-Z0-9_ -]{1,32}",label) and not label.startswith("-") else "unknown"
            by.append(dict(owner=owner,label=safe,source=source,rows=len(s),
                           **{k:int(s[k].sum()) for k in ("valid","vn","http_root","query","risky","https_other")}))
    overlap = [dict(left=i,right=j,urls=len(sets[i][0]&sets[j][0]),
                    opposite=sum(labels[i][u]!=labels[j][u] for u in labels[i].keys()&labels[j].keys()),domains=len(sets[i][1]&sets[j][1]))
               for i,j in combinations(sets,2)]
    assert len(files)==len(HASHES)
    for name,data in (("files",files),("screen",summary),("by_label",by),("overlap",overlap)):
        pd.DataFrame(data).to_csv(name+".csv",index=False)
    print("DONE",summary,flush=True)


if __name__=="__main__":
    main()
