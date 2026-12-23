"""Mine only cross-fitted predictions inside the current outer learn partition."""
import numpy as np
from sklearn.model_selection import GroupKFold

BLOCKS69 = dict(base=(),heading=(0,),positive=(),negative=(),hard=(),shuffle=())


def inner69(rows,groups,seed):
    outer = GroupKFold(3,shuffle=True,random_state=seed)
    for j,(pool,out) in enumerate(outer.split(rows,groups=groups[rows]),1):
        sub = rows[pool]
        train,cal = next(GroupKFold(5,shuffle=True,random_state=seed+j).split(sub,groups=groups[sub]))
        yield j,sub[train],sub[cal],rows[out]


def weights69(y,groups,full,z,seed):
    assert len(y)==len(groups)==len(full)==len(z)
    assert np.isfinite(z[:,0]).all() and np.isfinite(z[full]).all()
    _,ix = np.unique(groups,return_inverse=True)
    ix = ix.ravel()
    n = np.bincount(ix)
    pos = np.bincount(ix,weights=y)
    mixed = ((pos>0)&(pos<n))[ix]
    ix,y,z,mixed = ix[full],y[full],z[full],mixed[full]
    p = z@np.array([.25,.75])
    q = np.where(y==1,p,1-p)
    eligible = ~mixed&(q>=.05)
    hard = eligible&(q<.5)
    wrong = (z>=.5)!=y[:,None]
    info = dict(html=len(y),mixed=int(mixed.sum()),extreme=int(sum(q<.05)),
                excluded=int(sum(~eligible)),positive=int(sum(hard&(y==1))),
                negative=int(sum(hard&(y==0))),groups=len(np.unique(ix[hard])),
                common=int(sum(hard&wrong.all(1))),disagree=int(sum(hard&(wrong.sum(1)==1))))
    rng = np.random.default_rng(seed)
    result = {}
    for name,mask in (("positive",hard&(y==1)),("negative",hard&(y==0)),("hard",hard)):
        w = np.ones(len(y))
        w[mask] += 1/np.bincount(ix[mask])[ix[mask]]
        assert np.all(np.bincount(ix,weights=w-1)<=1+1e-9)
        for label in (0,1):
            m = y==label
            w[m] /= w[m].mean()
        assert np.all((w>0)&(w<=2))
        result[name] = w
    shuffled = result["hard"].copy()
    for label in (0,1):
        m = eligible&(y==label)
        shuffled[m] = rng.permutation(shuffled[m])
    result["shuffle"] = shuffled
    return result,info


def mine69(tr,merged,seed,k,y,full,text,a,abc,language,cell,history,inner,mining):
    random = 1000*seed+10*k
    seen = np.zeros(len(y),int)
    z = np.full((len(y),2),np.nan)
    for j,fit,cal,out in inner69(tr,merged,random):
        partition(merged,tr,fit,cal,out)
        for role,rows in zip(("learn","cal","score"),(fit,cal,out)):
            inner.append(dict(seed=seed,fold=k,inner=j,role=role,n=len(rows),
                              groups=len(np.unique(merged[rows])),
                              sha256=hashlib.sha256(rows.astype("<i8").tobytes()).hexdigest()))
        z[out],_,_,_ = fit_pair(fit,cal,out,4,y,full,text,a,abc,k,history,language,cell,"base")
        history[-1].update(seed=seed,mode="inner",inner=j,columns=62)
        seen[out] += 1
    assert np.array_equal(np.flatnonzero(seen),np.sort(tr)) and (seen[tr]==1).all()
    weights,info = weights69(y[tr],merged[tr],full[tr],z[tr],random+4)
    info.update(seed=seed,fold=k,n=len(tr))
    mining.append(info)
    print("MINING",info,flush=True)
    return weights
