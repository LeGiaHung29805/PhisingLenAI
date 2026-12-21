"""Read only audited development features and masked split metadata."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
from scipy.sparse import load_npz,vstack

# CONTRACT


def profiles(source,split,a,labels,groups,lex,names,features,parts):
    assert len(a)==lex.shape[0]==len(groups)==len(labels) and lex.shape[1]==2**21
    assert np.isfinite(lex.data).all() and set(labels)<= {0,1}
    for j,name in enumerate(names):
        v = a[:,j]
        valid = v[np.isfinite(v)]
        features.append(dict(source=source,split=split,feature=name,index=j,n=len(v),
                             finite=len(valid),unique=len(np.unique(valid)),nonzero=int((valid!=0).sum())))
    parts.append(dict(source=source,split=split,n=len(a),groups=len(np.unique(groups)),
                      positive=int(labels.sum()),negative=int((labels==0).sum()),
                      complete=int(np.isfinite(a).all(axis=1).sum()),empty_path=int(sum(a[:,3]==0)),
                      lexical_nonempty=int(sum(lex.getnnz(axis=1)>0))))


def run():
    features,parts = [],[]
    for key,name in (("vn","vn005.parquet"),("intl","phresh005.parquet")):
        df = pd.read_parquet(verified(name,PILOT[name]))
        with np.load(verified(key+"-keys.npz",PILOT[key+"-keys.npz"])) as keys:
            for field,col in (("groups","group_id"),("splits","split"),("labels","label")):
                assert np.array_equal(keys[field].astype(str),df[col].to_numpy().astype(str))
        assert df.groupby("group_id").split.nunique().max()==1
        assert set(df.split)==({"train","calibration","operating","challenge"} if key=="vn" else
                               {"train","calibration","validation"})
        lex = load_npz(verified(key+".npz",PILOT[key+".npz"]))
        names = NAMES[:21]+NAMES[22:28] if key=="vn" else NAMES
        a = np.full((len(df),len(names)),np.nan)
        for i,v in enumerate(df.features):
            assert len(v)==27 if key=="vn" else len(v)>=28 and int(df.coverage.iloc[i]) in (28,62)
            width = 27 if key=="vn" else int(df.coverage.iloc[i])
            a[i,:width] = v[:width]
        for split in sorted(df.split.unique()):
            ix = df.split.eq(split).to_numpy()
            profiles(key,split,a[ix],df.label.to_numpy()[ix],df.group_id.to_numpy()[ix],
                     lex[ix],names,features,parts)
    y,g,split,n,lex,a = load_inputs()
    assert n==89827
    lex,a = apply_patch(lex[:n],a[:n],patches(["dev020"]),np.ones(n,bool))
    profiles("scale020","train",a,y[:n],g[:n],lex,NAMES[:28],features,parts)
    channels = remap(mapping(),lex,a)
    assert len(np.unique(g[:n]))==72208
    report = dict(verified=HASHES,content_metadata_only=CONTENT,content_rows_read=0,
                  host_nonempty=int(sum(channels[:,:2**20].getnnz(axis=1)>0)),
                  path_nonempty=int(sum(channels[:,2**20:].getnnz(axis=1)>0)))
    assert all(d["access"]=="restricted" and not d["html"] for d in CONTENT)
    pd.DataFrame(features).to_csv("profiles.csv",index=False)
    pd.DataFrame(parts).to_csv("splits.csv",index=False)
    Path("audit.json").write_text(json.dumps(report,indent=2))
    print("DONE",parts,flush=True)


if __name__=="__main__":
    run()
