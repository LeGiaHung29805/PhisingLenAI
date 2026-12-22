"""Training weights and aggregate diagnostics for 041."""
import numpy as np
from sklearn.metrics import average_precision_score


def source_weights(src,mode):
    if set(src)!={"ph","vn"} or mode not in ("natural","balanced"):
        raise ValueError("Expected two fit sources and a registered arm")
    w = np.ones(len(src),dtype=np.float64)
    info = {}
    for s in ("ph","vn"):
        mask = src==s
        n = int(mask.sum())
        if mode=="balanced":
            w[mask] = len(src)/(2*n)
            assert np.isclose(w[mask].sum(),len(src)/2)
        info.update({s+"_rows":n,s+"_weight":float(w[mask][0]),s+"_total":float(w[mask].sum())})
    assert np.isclose(w.sum(),len(src))
    return (dict(sample_weight=w) if mode=="balanced" else {}),info


def describe(tag,src,y,raw,p):
    for s in ("ph","vn"):
        group = src==s
        for channel,z in [("svm",raw[:,0]),("forest",raw[:,1]),("calibrated",p)]:
            ap = average_precision_score(y[group],z[group])
            for label in (0,1):
                values = z[group&(y==label)]
                q = np.quantile(values,[.05,.5,.95,.98,.99])
                yield dict(**tag,source=s,channel=channel,ap=ap,label=label,n=len(values),
                           q05=q[0],q50=q[1],q95=q[2],q98=q[3],q99=q[4])


def paired(src,y,base,new,blocked):
    for s in ("ph","vn"):
        for label in (0,1):
            for view,mask in [("all",src==s),("blocked",(src==s)&blocked)]:
                ix = mask&(y==label)
                yield dict(source=s,label=label,view=view,n=int(ix.sum()),
                           to_positive=int((ix&~base&new).sum()),to_negative=int((ix&base&~new).sum()),
                           unchanged=int((ix&(base==new)).sum()))
