"""Compare duplicate definitions, query support and alternative group partitions."""
if "CFG" not in globals():
    import numpy as np
    import pandas as pd
    from .miss_audit_064 import weights


def partitions65(full,x):
    assert PARTITIONS["signature"]==INFO["signature"]
    data = np.load(verified("templates065.npy",PARTITIONS["sha256"]),allow_pickle=False)
    assert data.shape==(len(full),4) and data.dtype==np.dtype("<i4")
    assert (data[~full]==-1).all() and (data[full]>=0).all()
    html,visible,tree,n = data[full].T
    assert np.array_equal(n,x[:,29])
    return dict(html=html,visible=visible,dom_all=tree,
                dom=np.where(n>=20,tree,-1-np.arange(len(tree))))


def combined_groups(g,full,ids):
    # Union original groups sharing a template, including transitive links.
    _,ix = np.unique(g,return_inverse=True)
    ix = ix.ravel()
    parent = np.arange(ix.max()+1)

    def find(a):
        while parent[a]!=a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    first = {}
    for group,code in zip(ix[full],ids,strict=True):
        a,b = find(first.setdefault(code,group)),find(group)
        parent[max(a,b)] = min(a,b)
    return np.array([find(i) for i in ix])


def contrasts65(g,sets,st,measures,parts):
    names = ["query","svm","trees","shap_url","shap_html","shap_consistency","urgency",
             "usable","brand","sensitive","redirect","keyword","gap_b1","gap_b3"]
    names += [k for k in measures if k.startswith("phi_")]
    miss = sets["miss"]
    ids,n = np.unique(g[miss],return_counts=True)
    top = ids[np.lexsort((ids,-n))[:10]]
    remove = np.isin(g,top)
    query = measures["query"]
    assert (remove&miss).sum()==103 and not (miss&query).any()
    rows = []
    for cut in (False,True):
        for noq in (False,True):
            keep = (~remove if cut else np.ones(len(g),bool))
            if noq:
                keep &= ~query
            masks = [m&keep for m in sets.values()]
            for scale,index in dict(rows=g,groups=g,html=parts["html"],visible=parts["visible"],dom=parts["dom"]).items():
                ws = weights(index,st,masks,scale!="rows")
                for cohort,mask,w in zip(sets,masks,ws):
                    take = w>0
                    rows.append(dict(no_query=noq,exclude_top=cut,scale=scale,cohort=cohort,
                                     before=mask.sum(),n=take.sum(),groups=len(np.unique(g[take])),
                                     units=len(np.unique(index[take])),strata=len(np.unique(st[take])),
                                     mass=w.sum(),**{k:np.average(measures[k],weights=w) for k in names}))
    pd.DataFrame(rows).to_csv("query.csv",index=False)


def duplicates65(ids,g,y,miss):
    _,ix,n = np.unique(ids,return_inverse=True,return_counts=True)
    ix = ix.ravel()
    hits = np.bincount(ix[miss],minlength=len(n))
    positives = np.bincount(ix[y==1],minlength=len(n))
    pairs = np.unique(np.column_stack((ix,np.unique(g,return_inverse=True)[1].ravel())),axis=0)
    groups = np.bincount(pairs[:,0],minlength=len(n))
    mixed = (positives>0)&(positives<n)
    return dict(clusters=len(n),duplicate_clusters=sum(n>1),duplicate_rows=sum(n[n>1]),
                cross_clusters=sum(groups>1),cross_rows=sum(n[groups>1]),mixed_clusters=mixed.sum(),
                miss_clusters=sum(hits>0),miss_with_peer=sum(hits[hits>1]),
                miss_redundant=miss.sum()-sum(hits>0),miss_largest=hits.max(),
                miss_any_peer=sum(hits[n>1]),miss_other_group=sum(hits[groups>1]),
                miss_mixed=sum(hits[mixed]),miss_other_rows=sum(hits[n>hits]))


def study65(y,g,full,text,a,abc,pred):
    parts = partitions65(full,abc[full])
    miss = (y==1)&full&(~pred["base","B1"]&~pred["base","B3"]).all(axis=0)
    summary = []
    overlap = []
    for name,ids in parts.items():
        row = duplicates65(ids,g[full],y[full],miss[full])
        summary.append(dict(kind=name,**row))
        print("PARTITION",name,row,flush=True)
    pd.DataFrame(summary).to_csv("duplicates.csv",index=False)
    merged = combined_groups(g,full,parts["dom"])
    need = len(np.unique(merged))<len(np.unique(g))
    print("GROUPS",len(np.unique(g)),len(np.unique(merged)),flush=True)
    indices = np.cumsum(full)-1
    history,metrics,detail,splits = [],[],[],[]
    for seed in SEEDS[1:]:
        for k,learn,cal,tune,held in splits_for(g,seed):
            for name,ids in parts.items():
                left = ids[indices[learn[full[learn]]]]
                right = held[full[held]]
                leaked = np.isin(ids[indices[right]],left)
                overlap.append(dict(seed=seed,fold=k,kind=name,n=len(right),shared=leaked.sum(),
                                    misses=miss[right].sum(),miss_shared=sum(leaked&miss[right])))
        if not need:
            continue
        predictions,scores = {},{}
        seen = np.zeros(len(y),int)
        for k,learn,cal,tune,held in splits_for(merged,seed):
            blocks = (learn,cal,tune,held)
            partition(g,np.arange(len(y)),*blocks)
            assert sum(len(np.unique(parts["dom"][indices[b[full[b]]]])) for b in blocks)==len(np.unique(parts["dom"]))
            for role,ix in zip(("learn","cal","tune","held"),blocks):
                splits.append(dict(seed=seed,fold=k,role=role,n=len(ix),groups=len(np.unique(merged[ix])),
                                   sha256=hashlib.sha256(ix.astype("<i8").tobytes()).hexdigest()))
            seen[held] += 1
            target = np.r_[tune,held]
            z,_,_,_ = fit_pair(learn,cal,target,4,y,full,text,a,abc,k,history)
            history[-1].update(seed=seed)
            cuts = {name:CUTS[seed,k,name] for name in ("B1","B3",*WEIGHTS)}
            routes = list(fixed(z[:,0],z[:,1],full[target],cuts))
            routes.append(("B3",z[:,1],z[:,1]>=cuts["B3"]))
            for name,v,d in routes:
                predictions.setdefault(name,np.zeros(len(y),bool))[held] = d[len(tune):]
                scores.setdefault(name,np.zeros(len(y)))[held] = v[len(tune):]
                for part,ix,sl in (("tune",tune,slice(len(tune))),("held",held,slice(len(tune),None))):
                    m = full[ix] if name=="B3" else np.ones(len(ix),bool)
                    detail.append(dict(seed=seed,fold=k,part=part,route=name,threshold=cuts[name],
                                       **stats(y[ix][m],d[sl][m],v[sl][m])))
        assert (seen==1).all()
        common = full&(y==1)&~predictions["B1"]&~predictions["B3"]
        for name,d in predictions.items():
            use = full if name=="B3" else np.ones(len(y),bool)
            metrics.append(dict(seed=seed,route=name,old_missed=sum(miss&~d),
                                common=common.sum(),old_common=sum(miss&common),
                                **stats(y[use],d[use],scores[name][use])))
            print("REGROUP",seed,name,metrics[-1]["tp"],metrics[-1]["fp"],flush=True)
    pd.DataFrame(overlap).to_csv("overlap.csv",index=False)
    if need:
        for name,rows in dict(history=history,metrics=metrics,folds=detail,splits=splits).items():
            pd.DataFrame(rows).to_csv("grouped_"+name+".csv",index=False)
