"""Aggregate held-out diagnostics, never export per-row results."""
import numpy as np
import pandas as pd


def gap_bin(distance):
    return np.select([distance<=0,distance<=.05,distance<=.15,distance<=.30],
                     ["flag","near","mid","far"],default="deep")


def summarize(a,y,g,folds,gaps,signals,coverage):
    _,inv,n = np.unique(g,return_inverse=True,return_counts=True)
    size = n[inv]
    host = np.select([a[:,1]<=12,a[:,1]<=20],["short","medium"],default="long")
    path = np.where((a[:,3]==1)&(a[:,5]==1),"root","other")
    axes = dict(total=np.full(len(y),"all"),host=host,path=path,query=a[:,4]>0,
                subdomain=a[:,6]>0,https=a[:,21]>0,
                group_size=np.select([size==1,size<=5],["one","2-5"],default="6+"),
                host_path=np.char.add(np.char.add(host,"_"),path),
                coverage=np.select([coverage<.8,coverage<.95],["low","medium"],default="high"),
                components=np.array([format(i,"03b") for i in signals]),
                gap022=gap_bin(gaps[0]),gapAVG=gap_bin(gaps[1]))
    pred = gaps<=0
    joint = (y==1)&~pred.any(axis=0)
    rows = []
    for fold in [-1,0,1,2,3,4]:
        scope = np.ones(len(y),bool) if fold<0 else folds==fold
        for axis,levels in axes.items():
            for level in np.unique(levels[scope]):
                mask = scope&(levels==level)
                pos,neg = mask&(y==1),mask&(y==0)
                j = mask&joint
                row = dict(fold="all" if fold<0 else str(fold),axis=axis,level=str(level),
                           positive=pos.sum(),negative=neg.sum(),joint=j.sum(),
                           joint_rate=j.sum()/pos.sum() if pos.any() else None,
                           joint_share=j.sum()/max(1,(scope&joint).sum()),
                           groups=len(np.unique(g[mask])),joint_groups=len(np.unique(g[j])))
                for name,p in zip(("022","AVG"),pred):
                    row["fn"+name] = (pos&~p).sum()
                    row["fp"+name] = (neg&p).sum()
                    row["tn"+name] = (neg&~p).sum()
                rows.append(row)
    return pd.DataFrame(rows)


def verify_replay(reference):
    from io import StringIO
    for name,raw in reference.items():
        expected = pd.read_csv(StringIO(raw),dtype={"model":str})
        actual = pd.read_csv(name+".csv",dtype={"model":str})
        pd.testing.assert_frame_equal(actual,expected,rtol=0,atol=1e-10)
    print("VERIFIED 028",list(reference),flush=True)
