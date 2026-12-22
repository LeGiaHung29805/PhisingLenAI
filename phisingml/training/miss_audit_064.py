"""Aggregate three-way comparison of held scores and static indicators."""
if "CFG" not in globals():
    import numpy as np


def weights(groups,strata,masks,equal):
    # Standardize both controls to the distribution of supported error strata.
    size = int(strata.max())+1
    base,mass = [],[]
    for mask in masks:
        _,ix,n = np.unique(groups[mask],return_inverse=True,return_counts=True)
        w = np.zeros(len(groups))
        w[mask] = 1/n[ix] if equal else 1.
        base.append(w)
        mass.append(np.bincount(strata,weights=w,minlength=size))
    common = np.min(mass,axis=0)>0
    if not common.any():
        raise ValueError("No shared strata")
    target = mass[0]*common
    return [w*(target/np.where(m>0,m,1))[strata] for w,m in zip(base,mass)]


def cohorts64(y,g,b1,b3):
    pos = y==1
    miss = pos & (~b1 & ~b3).all(axis=0)
    eligible = ~np.isin(g,g[miss])
    return dict(miss=miss,hit=eligible & pos & (b1 & b3).all(axis=0),
                legit=eligible & ~pos)


def investigate(y,g,full,cell,abc,dom,pred,gaps,attrib,components):
    y,g,cell,x,dom,attrib,components = (v[full] for v in (y,g,cell,abc,dom,attrib,components))
    gaps = gaps[:,full]
    assert np.isfinite(gaps).all()
    b1,b3 = (pred["base",r][:,full] for r in ("B1","B3"))
    assert np.array_equal(gaps<=0,np.stack([b1,b3],axis=2))
    assert ((y==1)&~b1&~b3).sum(axis=1).tolist()==[523,483,526,499,496]
    sets = cohorts64(y,g,b1,b3)
    miss = sets["miss"]
    assert miss.sum()==327 and len(np.unique(g[miss]))==206
    f = flags(x,dom)
    clean = ~(f["small"]|f["incomplete"]|f["sparse"])
    f.update(no_anchor=dom[:,0]==1,no_target=dom[:,1]==1,usable=dom[:,4]>0,
             internal_only=dom[:,2]==1,absent=dom[:,4]==0,unflagged=clean,
             overlap063=clean&(dom[:,4]==0),meta=x[:,42]>0,inline=x[:,43]>0,
             brand=x[:,61]>0,keyword=x[:,26]>0,urgency=x[:,48]>0,
             https=cell>=2,root=cell%2==1,query=x[:,4]>0)
    assert f["overlap063"].sum()==723
    near = (gaps<=.05).any(axis=0)
    f.update(far=(gaps>.05).all(axis=(0,2)),near_b1=near[:,0],near_b3=near[:,1])
    bits = ("redirect","sensitive","brand","keyword","urgency")
    pattern = sum((1<<j)*f[k].astype(int) for j,k in enumerate(bits))
    f["none5"] = pattern==0
    f["clear_usable"] = clean & f["usable"]
    f["far_signal"] = f["far"] & ~f["none5"]
    for trial in ("base",*BLOCKS):
        for route in WEIGHTS:
            hits = pred[trial,route][:,full].sum(axis=0)
            for minimum in (1,3,5):
                f[f"{trial}_{route}_{minimum}"] = hits>=minimum
    _,st = np.unique(np.column_stack((cell,np.digitize(x[:,28],[4096,16384,65536,262144]),
                                      np.digitize(x[:,29],[20,100,500]))),axis=0,return_inverse=True)
    st = st.ravel()
    measures = dict(f,svm=components[:,0],trees=components[:,1],
                    gap_b1=gaps[:,:,0].mean(axis=0),gap_b3=gaps[:,:,1].mean(axis=0))
    for lo,hi,name in ((0,28,"url"),(28,52,"html"),(52,62,"consistency")):
        measures["shap_"+name] = attrib[:,lo:hi].sum(axis=1)
    measures.update({"phi_"+n:attrib[:,i] for i,n in enumerate(NAMES)})
    summary,profiles,patterns,dist = [],[],[],[]
    for mode in ("raw","rows","groups"):
        ws = list(sets.values()) if mode=="raw" else weights(g,st,list(sets.values()),mode=="groups")
        for cohort,w in zip(sets,ws):
            m = w>0
            summary.append(dict(mode=mode,cohort=cohort,n=m.sum(),groups=len(np.unique(g[m])),
                                strata=len(np.unique(st[m])),mass=w.sum(),
                                **{k:np.average(v,weights=w) for k,v in measures.items()}))
    for cohort,mask in sets.items():
        for c in (-1,0,1,2,3):
            m = mask if c<0 else mask&(cell==c)
            _,freq = np.unique(g[m],return_counts=True)
            profiles.append(dict(cohort=cohort,cell=c,n=m.sum(),groups=len(freq),
                                 largest=freq.max(initial=0),top10=np.sort(freq)[-10:].sum(),
                                 **{k:v[m].sum() for k,v in f.items()}))
        for i in range(32):
            m = mask & (pattern==i)
            patterns.append(dict(cohort=cohort,pattern=i,n=m.sum(),groups=len(np.unique(g[m])),
                                 far=f["far"][m].sum(),**{k:int(bool(i&(1<<j))) for j,k in enumerate(bits)}))
        for j,route in enumerate(("B1","B3")):
            for name,values in (("closest",gaps[:,mask,j].min(axis=0)),("mean",gaps[:,mask,j].mean(axis=0))):
                q = np.quantile(values,[.1,.5,.9])
                dist.append(dict(cohort=cohort,route=route,stat=name,p10=q[0],median=q[1],p90=q[2]))
    for name,rows in dict(contrasts=summary,cohort_profile=profiles,patterns=patterns,distances=dist).items():
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    print("AUDIT064",miss.sum(),sum(miss&f["overlap063"]),sum(miss&f["far"]),flush=True)
