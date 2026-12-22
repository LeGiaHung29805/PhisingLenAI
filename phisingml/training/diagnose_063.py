"""Aggregate associations within comparable static snapshots, never new labels."""
if "CFG" not in globals():
    import numpy as np


def matched(strata,g,left,right,outcome,equal):
    assert not (left & right).any()
    size = int(strata.max())+1
    counts,weights,totals = [],[],[]
    for m in (left,right):
        _,ix,n = np.unique(g[m],return_inverse=True,return_counts=True)
        w = 1/n[ix] if equal else np.ones(m.sum())
        counts.append(np.bincount(strata[m],minlength=size))
        weights.append(np.bincount(strata[m],weights=w,minlength=size))
        totals.append(np.bincount(strata[m],weights=w*outcome[m],minlength=size))
    mass = np.minimum(*weights)
    ok = mass>0
    row = dict(left=left.sum(),right=right.sum(),left_used=counts[0][ok].sum(),
               right_used=counts[1][ok].sum(),overlap=ok.sum(),mass=mass.sum())
    if ok.any():
        a,b = [np.average(v[ok]/w[ok],weights=mass[ok]) for v,w in zip(totals,weights)]
        row.update(exposed=a,control=b,gap=a-b)
    return row


def flags(x,dom):
    return dict(small=(x[:,28]<4096)|(x[:,29]<20),incomplete=x[:,51]<1,
                sparse=x[:,49]<.01,external_script=x[:,37]>0,
                redirect=(x[:,42]>0)|(x[:,43]>0),form=x[:,30]>0,
                sensitive=dom[:,11]>0,external_action=dom[:,15]>0,
                no_title=x[:,44]>0)


def audit(y,g,full,cell,abc,dom,pred):
    x,dom,y,g,cell = (v[full] for v in (abc,dom,y,g,cell))
    f = flags(x,dom)
    clean = ~(f["small"]|f["incomplete"]|f["sparse"])
    _,ix,n = np.unique(g,return_inverse=True,return_counts=True)
    scopes = dict(all=y>=0,unflagged=clean,flagged=~clean,singleton=n[ix]==1)
    groups = dict(no_anchor=dom[:,0]==1,no_usable_target=dom[:,1]==1,
                  usable=dom[:,4]>0,absent=dom[:,4]==0)
    assert (sum(groups[k] for k in ("no_anchor","no_usable_target","usable"))==1).all()
    parts = np.column_stack((cell,np.digitize(x[:,28],[4096,16384,65536,262144]),
                             np.digitize(x[:,29],[20,100,500]),f["form"],f["external_script"]))
    _,strata = np.unique(parts,axis=0,return_inverse=True)
    strata = strata.ravel()
    profile,effects,comparisons = [],[],[]
    base = pred["base","W25"][:,full]
    for scope,eligible in scopes.items():
        for state,mask in groups.items():
            m = eligible & mask
            key = dict(scope=scope,state=state)
            for c in (-1,0,1,2,3):
                for label in (0,1):
                    a = m & (y==label)
                    if c>=0:
                        a &= cell==c
                    profile.append(dict(**key,cell=c,label=label,n=a.sum(),groups=len(np.unique(g[a])),
                                        **{k:v[a].sum() for k,v in f.items()}))
            for trial in BLOCKS:
                d = pred[trial,"W25"][:,full]
                for s,seed in enumerate(SEEDS[1:]):
                    recovered = m & (y==1) & ~base[s] & d[s]
                    freq = np.bincount(ix[recovered])
                    effects.append(dict(**key,trial=trial,seed=seed,n=m.sum(),
                                        rescued_groups=(freq>0).sum(),max_rescued=freq.max(initial=0),
                                        **changes(y,g,m,base[s],d[s])))
            if state=="usable":
                continue
            ref = eligible & groups["usable"]
            for equal in (False,True):
                tag = dict(**key,equal_group=equal)
                comparisons.append(dict(**tag,measure="prevalence",trial="none",
                                        **matched(strata,g,m,ref,y,equal)))
                for trial in BLOCKS:
                    delta = pred[trial,"W25"][:,full].mean(axis=0)-base.mean(axis=0)
                    for label,measure in enumerate(("delta_fpr","delta_recall")):
                        cls = y==label
                        comparisons.append(dict(**tag,measure=measure,trial=trial,
                                                **matched(strata,g,m&cls,ref&cls,delta,equal)))
    for name,rows in dict(profile=profile,effects=effects,matched=comparisons).items():
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    print("AUDIT",len(y),clean.sum(),len(comparisons),flush=True)


