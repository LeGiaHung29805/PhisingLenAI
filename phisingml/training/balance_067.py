"""Training-only reweighting and exact group composition controls."""
import numpy as np


def balance67(y,language,cell,mode,base):
    if mode not in ("lang","url","joint"):
        return base
    w = np.ones(len(y)) if base is None else base.copy()
    code = dict(lang=language,url=cell,joint=4*language+cell)[mode]
    for label in (0,1):
        selected = (y==label)&(code>=0)
        if not selected.any():
            continue
        _,inv,n = np.unique(code[selected],return_inverse=True,return_counts=True)
        factor = np.clip(np.sqrt(n.mean()/n[inv.ravel()]),.5,2)
        w[selected] *= factor/np.average(factor,weights=w[selected])
    return w


def match67(ix,g,y,full,keep,seed):
    from collections import defaultdict
    rng = np.random.default_rng(seed)
    ids,inv = np.unique(g[ix],return_inverse=True)
    counts = np.zeros((len(ids),4),int)
    np.add.at(counts,(inv.ravel(),2*full[ix].astype(int)+y[ix].astype(int)),1)
    ref = np.isin(ids,g[ix[keep[ix]]])
    buckets = defaultdict(list)
    for i,profile in enumerate(counts):
        buckets[tuple(profile)].append(i)
    selected = np.zeros(len(ids),bool)
    for members in buckets.values():
        selected[rng.choice(members,size=int(ref[members].sum()),replace=False)] = True
    assert ref.sum()==selected.sum() and np.array_equal(counts[ref].sum(0),counts[selected].sum(0))
    return ix[selected[inv.ravel()]],int(sum(selected&~ref))
