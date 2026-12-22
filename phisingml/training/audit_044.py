"""044 diagnostics. All frequency estimates use fit groups only."""
import numpy as np
from scipy.sparse import csr_matrix


def support044(x,groups):
    # Unique (component, column) pairs, regardless of repeated rows or counts.
    _,idx = np.unique(groups,return_inverse=True)
    pairs = csr_matrix((np.ones(x.nnz,dtype=np.int32),
                        (np.repeat(idx,np.diff(x.indptr)),x.indices)),
                       shape=(idx.max()+1,x.shape[1]))
    return np.asarray(pairs.getnnz(axis=0)).ravel()


def load044(old,new,a):
    paths = {k:verified(k,v) for k,v in SUFFIX["hashes"].items()}
    with np.load(paths["tails044.npz"]) as link:
        keys = np.array(list(fingerprints(old,a)),dtype="S64")
        pos = np.searchsorted(link["keys"],keys)
        assert np.array_equal(keys,link["keys"][pos])
        tail = link["tail"][pos]
    left = load_npz(paths["old044.npz"])[pos]
    right = load_npz(paths["new044.npz"])[pos]
    assert (old-left).min()>=0 and (new[:,:2**20]-right).min()>=0
    assert np.array_equal(tail>=0,right.getnnz(axis=1)>0)
    assert np.array_equal(tail>=0,left.getnnz(axis=1)>0)
    assert not np.any((tail>=0)&(a[:,19]>0))
    log("TAIL VERIFIED",len(tail),int((tail>=0).sum()),len(np.unique(tail[tail>=0])))
    return left,right,tail


def contributions044(store,f,part,bundle,counts,y,support):
    keep,tf,_,svm,_,trial = bundle
    k = int(keep[:2**20].sum())
    text = weighted(tf.transform(counts[:,keep]),keep,trial)[:,:k]
    host = counts[:,:2**20]
    retained = np.flatnonzero(keep)[:k]
    coef = svm.coef_[0,:k]
    bins = np.digitize(support,[1,2,6,50])
    values = {}
    for b,name in enumerate(("unseen","one","two_five","six_49","common50")):
        mask = bins==b
        active = mask[retained]
        v = text@(coef*active)
        absolute = text@(np.abs(coef)*active)
        raw = host@mask.astype(np.float32)
        values[name] = v
        for label in (0,1):
            ix = y==label
            store["support"].append(dict(fold=f,part=part,band=name,label=label,n=int(ix.sum()),
                retained=int(active.sum()),rows=int((raw[ix]>0).sum()),grams=int(raw[ix].sum()),
                signed=float(v[ix].sum()),absolute=float(absolute[ix].sum())))
    np.testing.assert_allclose(sum(values.values()),text@coef,atol=1e-7)
    return values


def sensitivity044(store,f,models,old,new,a,y,g,fit,held,z,frozen):
    left,right,tail = store["suffix"]
    support = support044(new[fit,:2**20],g[fit])
    contributions044(store,f,"fit",models[1],new[fit],y[fit],support)
    x,hp,xnum,truth = old[held],new[held],a[held],y[held]
    vals = contributions044(store,f,"held",models[1],hp,truth,support)
    frame = store["frames"][-1]
    store["contrast"].extend(dict(fold=f,**r) for r in paired043(frame,vals))
    altered = xnum.copy()
    altered[:,25] = 0
    xo = x-left[held]
    hn = hstack([hp[:,:2**20]-right[held],hp[:,2**20:]],format="csr")
    variants = dict(base=z,flag=triple(models,(x,hp),altered),
                    suffix=triple(models,(xo,hn),xnum),both=triple(models,(xo,hn),altered))
    for name,mask in [("rare026",(support>=1)&(support<=5)),("host026",np.ones_like(support,bool))]:
        filtered = hp.copy()
        filtered.data[np.r_[mask,np.zeros(2**20,bool)][filtered.indices]] = 0
        filtered.eliminate_zeros()
        changed = z.copy()
        changed[:,1] = margins(models[1],filtered,xnum)[:,0]
        variants[name] = changed
    t = tail[held]
    gids = np.unique(np.column_stack([tail[fit],g[fit]]),axis=0)
    lookup = np.bincount(gids[gids[:,0]>=0,0],minlength=int(tail.max())+1)
    freq = lookup[t]
    root,https,risk = xnum[:,3]==1,xnum[:,21]==1,xnum[:,25]==1
    masks = dict(all=np.ones(len(t),bool),https_root=https&root,https_other=https&~root,
                 http_root=~https&root,http_other=~https&~root,risk=risk,unflagged=~risk,
                 no_tail=t<0,unseen=(t>=0)&(freq==0),few=(t>=0)&(freq>0)&(freq<50),
                 frequent=(t>=0)&(freq>=50))
    for method in METHODS:
        layer,cuts = frozen[method]
        for variant,values in variants.items():
            if method=="022" and variant.endswith("026"):
                continue
            p = layer.predict_proba(inputs(method,values))[:,1]
            pred = p>=cuts["primary"]
            if variant=="base":
                base = pred
                assert np.array_equal(base,frame["avg" if method=="AVG" else "b022"])
            if variant=="flag":
                assert np.array_equal(base[~risk],pred[~risk])
            if variant=="suffix":
                assert np.array_equal(base[t<0],pred[t<0])
            for key,m in masks.items():
                pos,neg = m&(truth==1),m&(truth==0)
                store["impact"].append(dict(fold=f,model=method,variant=variant,subset=key,
                    tp=int(sum(pos&pred)),fp=int(sum(neg&pred)),tn=int(sum(neg&~pred)),fn=int(sum(pos&~pred)),
                    rescued=int(sum(pos&~base&pred)),lost=int(sum(pos&base&~pred)),
                    added_fp=int(sum(neg&~base&pred)),removed_fp=int(sum(neg&base&~pred))))
    log("SENSITIVITY",f,len(held))
