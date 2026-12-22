"""Offline Kaggle audit of static features, with no estimator or threshold fitting."""
import hashlib
import json
from pathlib import Path
import time

import numpy as np
import pandas as pd

# CONTRACT


def checked(name,expected):
    file, = Path("/kaggle/input").rglob(name)
    with file.open("rb") as stream:
        assert hashlib.file_digest(stream,"sha256").hexdigest()==expected
    return file


def inputs():
    path = checked("phresh005.parquet",PILOT["phresh005.parquet"])
    source = json.loads(path.with_name("source.json").read_bytes())
    assert source["revision"]==INFO["revision"] and source["split_hash"]==INFO["split"]
    keys = np.load(checked("intl-keys.npz",PILOT["intl-keys.npz"]))
    train = keys["splits"]=="train"
    df = pd.read_parquet(path,filters=[("split","=","train")])
    assert len(df)==10889 and df.group_id.nunique()==9169 and df.label.sum()==4297
    for k,c in (("groups","group_id"),("labels","label"),("splits","split")):
        assert np.array_equal(keys[k][train].astype(str),df[c].to_numpy().astype(str))
    assert not np.intersect1d(keys["groups"][train],keys["groups"][~train]).size
    assert signature(df)==INFO["signature"]
    assert json.loads(checked("dom059.json",META_SHA).read_bytes())==INFO
    x = np.load(checked("dom059.npz",INFO["sha256"]),allow_pickle=False)["values"]
    assert x.shape==(len(df),len(INFO["names"]))
    full = df.coverage.eq(62).to_numpy()
    assert full.sum()==10787 and np.isnan(x[~full]).all() and np.isfinite(x[full]).all()
    a = np.stack([v[:28] for v in df.features])
    # The only change to path length in 020 is empty (0) -> slash (1).
    assert (a[:,3]>=0).all() and sum(a[:,3]==0)==386
    cell = 2*(a[:,21]==1).astype(int)+(a[:,3]<=1)
    old = np.stack(df.loc[full,"features"])
    return df.label.to_numpy(dtype=int),df.group_id.to_numpy(),cell,full,old,x[full]


def audit(y,g,cell,full,old,x,names):
    tab = pd.DataFrame(x,columns=names)
    binary = [n for n in names if n not in ("internal_ratio","usable_links")]
    assert tab[binary].isin([0,1]).all().all()
    assert tab.internal_ratio.between(0,1).all() and (tab.usable_links>=0).all()
    assert (tab.iloc[:,:4].sum(axis=1)==1).all()
    assert ((tab.usable_links==0)==((tab.no_anchor+tab.no_usable_target)==1)).all()
    assert (tab.password_otp_same_form<=tab.password_form).all()
    assert (tab.password_otp_same_form<=tab.otp_form).all()
    assert (tab.sensitive_action_external<=tab.sensitive_form).all()
    assert (tab.sensitive_override_external<=tab.sensitive_override).all()
    assert (tab.sensitive_override<=tab.sensitive_form).all()
    assert (tab.sensitive_action_downgrade.to_numpy()<=cell[full]//2).all()
    legacy = ((old[:,32]>0)|(old[:,33]>0)) & (old[:,35]>0)
    specific = (tab.sensitive_action_external==1).to_numpy()
    zero = old[:,36]==0
    counts,features,comparison,quality = [],[],[],[]
    for j,name in enumerate(names):
        v = x[:,j]
        quality.append(dict(feature=name,unique=len(np.unique(v)),minimum=v.min(),maximum=v.max(),
                            duplicate_new="|".join(names[i] for i in range(j) if np.array_equal(x[:,i],v)),
                            duplicate_old="|".join(str(i) for i in range(62) if np.array_equal(old[:,i],v))))
    for c in (-1,0,1,2,3):
        for label in (-1,0,1):
            sel = ((cell==c)|(c==-1)) & ((y==label)|(label==-1))
            mask = sel[full]
            n,total = int(mask.sum()),int(sel.sum())
            key = dict(cell=c,label=label)
            counts.append(dict(**key,total=total,groups=len(np.unique(g[sel])),eligible=n,
                               missing=total-n,extracted=n,coverage=n/total))
            comparison.append(dict(**key,n=n,old_zero=sum(mask&zero),
                zero_no_anchor=sum(mask&zero&(x[:,0]==1)),
                zero_unusable=sum(mask&zero&(x[:,1]==1)),
                zero_internal=sum(mask&zero&(x[:,2]==1)),
                zero_external=sum(mask&zero&(x[:,3]==1)),
                legacy_only=sum(mask&legacy&~specific),specific_only=sum(mask&~legacy&specific),
                both=sum(mask&legacy&specific),neither=sum(mask&~legacy&~specific)))
            for j,name in enumerate(names):
                v = x[mask,j]
                active = int(np.count_nonzero(v))
                features.append(dict(**key,feature=name,available=n,active=active,
                                     active_rate=active/n if n else None,
                                     mean=float(v.astype(float).mean()) if n else None))
    return dict(coverage=counts,features=features,comparison=comparison,quality=quality)


def run():
    start = time.monotonic()
    y,g,cell,full,old,x = inputs()
    report = audit(y,g,cell,full,old,x,INFO["names"])
    for row in report["coverage"]:
        if row["cell"]>=0 and row["label"]>=0:
            assert row["total"]==EXPECTED[row["cell"],row["label"]]
        print("COVERAGE",row,flush=True)
    for file,rows in report.items():
        pd.DataFrame(rows).to_csv(file+".csv",index=False)
    conf = dict(source=INFO,device="CPU",fit=False,spec="160e6d0",pilot=PILOT,
                seconds=time.monotonic()-start,pandas=pd.__version__,numpy=np.__version__)
    Path("run.json").write_text(json.dumps(conf,indent=2))
    print("DONE",conf["seconds"],flush=True)


if __name__=="__main__":
    run()
