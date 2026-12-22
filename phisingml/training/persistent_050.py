"""Group-level diagnosis. All row-level evidence stays in memory."""
if "CFG" not in globals():
    import numpy as np
    import pandas as pd


def repeat_groups(hits,idx):
    flags = np.zeros((len(hits),idx.max()+1),bool)
    for f,h in zip(flags,hits):
        f[idx[h]] = True
    return np.flatnonzero(flags.all(axis=0)),flags.any(axis=0)


def match(idx,y,full,counts,cases,clean):
    # Each control group has equal mass within its size and coverage stratum.
    bins = np.digitize(np.bincount(idx),[2,3,6])
    pools = {}
    for b in range(4):
        for h in (False,True):
            ix = np.flatnonzero((y==0)&clean[idx]&(bins[idx]==b)&(full==h))
            if len(ix):
                _,inv,n = np.unique(idx[ix],return_inverse=True,return_counts=True)
                pools[b,h] = (ix,1/(len(n)*n[inv]))
    pairs = []
    for group in cases:
        ix = np.flatnonzero((idx==group)&(y==0))
        ix = ix[counts[ix]==counts[ix].max()]
        if all((bins[group],h) in pools for h in full[ix]):
            pairs.append((ix,[pools[bins[group],h] for h in full[ix]]))
    return pairs


def profile(label,pairs,values,names,kind,out,html=False):
    case,control = [],[]
    for ix,refs in pairs:
        if html and not np.isfinite(values[ix]).all():
            continue
        case.append(values[ix].mean(axis=0))
        control.append(np.mean([w@values[j] for j,w in refs],axis=0))
    if case:
        for name,x,c in zip(names,np.array(case).T,np.array(control).T):
            out.append(dict(cohort=label,kind=kind,feature=name,groups=len(x),case=x.mean(),
                            control=c.mean(),delta=(x-c).mean(),higher=int(sum(x>c)),lower=int(sum(x<c))))


def explain(y,g,full,a,abc,z,shap,hits,cuts):
    _,idx = np.unique(g,return_inverse=True)
    sets,ever = zip(*(repeat_groups(hits[n],idx) for n in WEIGHTS))
    clean = ~(ever[0]|ever[1])
    common = np.intersect1d(*sets)
    assert tuple(map(len,sets))==(57,53)
    groups,components,profiles = [],[],[]
    # Identical vectors are a weak ambiguity signal, not a label verdict.
    pos_groups = np.unique(idx[y==1])
    positive = {(bool(full[i]),(abc[i] if full[i] else a[i]).tobytes()) for i in np.flatnonzero(y==1)}
    conflict = np.array([(bool(full[i]),(abc[i] if full[i] else a[i]).tobytes()) in positive
                         for i in range(len(y))])
    for (name,w),cases in zip(WEIGHTS.items(),sets):
        counts = hits[name].sum(axis=0)
        for tag,subset in (("all",cases),("shared",common),("only",np.setdiff1d(cases,common))):
            if not len(subset):
                continue
            label = name+"_"+tag
            selected = hits[name] & np.isin(idx,subset)[None,:]
            s,i = np.where(selected)
            pairs = match(idx,y,full,counts,subset,clean)
            groups.append(dict(cohort=label,groups=len(subset),events=len(i),rows=len(np.unique(i)),
                               same_row_groups=len(np.unique(idx[i[counts[i]==5]])),matched=len(pairs),
                               mixed_labels=len(np.intersect1d(subset,pos_groups)),
                               vector_conflicts=len(np.unique(idx[i[conflict[i]]])),missing=sum(~full[i])))
            keep = full[i]
            p,q = z[s[keep],i[keep]].T
            t = cuts[name][s[keep],i[keep]]
            if len(p):
                margin = w*p+(1-w)*q-t
                assert (margin>=0).all()
                components.append(dict(cohort=label,n=len(p),both=sum((p>=t)&(q>=t)),
                                       b1_only=sum((p>=t)&(q<t)),b3_only=sum((p<t)&(q>=t)),
                                       b1_sufficient=sum(w*p>=t),b3_sufficient=sum((1-w)*q>=t),
                                       b1_mean=p.mean(),b3_mean=q.mean(),cut_mean=t.mean(),
                                       margin_median=np.median(margin),within_005=sum(margin<=.05)))
            def add(v,names,kind,html=False):
                profile(label,pairs,v,names,kind,profiles,html)
            add(a,NAMES[:28],"canonical_url")
            add(abc,NAMES,"raw_b3",True)
            add((abc>0).astype(float)*np.where(full[:,None],1.,np.nan),NAMES,"present",True)
            add(z.mean(axis=0)[:,:1],["p_b1"],"scores")
            add(z.mean(axis=0)[:,1:],["p_b3"],"scores",True)
            add(shap,NAMES,"shap",True)
            add(np.column_stack([shap[:,l:r].sum(axis=1) for l,r in ((0,28),(28,52),(52,62))]),
                ["url","html","consistency"],"shap_block",True)
    return dict(cohorts=groups,components=components,profiles=profiles)


def run():
    start = time.monotonic()
    assert sklearn.__version__==CFG["sklearn"] and catboost.__version__==CFG["catboost"]
    cfg = dict(CFG,device="CPU",spec="09aef94",cat_params=CB,lr=LR,platt_C=10000,
               interaction_C=10,weights=WEIGHTS,outer=5,partition=8,nonroot_positive=3,
               seeds=SEEDS[1:],budget_per_thousand=15)
    print("CONFIG",json.dumps(cfg),flush=True)
    y,g,full,text,a,abc = inputs()
    history,splits,detail = [],[],[]
    shape = (5,len(y))
    hits = {name:np.zeros(shape,bool) for name in WEIGHTS}
    cuts = {name:np.zeros(shape) for name in WEIGHTS}
    scores = np.full((*shape,2),np.nan)
    shap = np.zeros_like(abc,dtype=float)
    shap[~full] = np.nan
    for s,seed in enumerate(SEEDS[1:]):
        seen = np.zeros(len(y),int)
        for k,learn,cal,tune,held in splits_for(g,seed):
            print("SPLIT",seed,k,flush=True)
            for role,ix in zip(("learn","cal","tune","held"),(learn,cal,tune,held)):
                splits.append(dict(seed=seed,fold=k,role=role,n=len(ix),groups=len(np.unique(g[ix])),
                                   sha256=hashlib.sha256(ix.astype("<i8").tobytes()).hexdigest()))
            target = np.r_[tune,held]
            z,cb,platt = fit_pair(learn,cal,target,4,y,full,text,a,abc,k,history)
            seen[held] += 1
            scores[s,held] = z[len(tune):]
            h = held[full[held]]
            phi = cb.get_feature_importance(catboost.Pool(abc[h]),type="ShapValues",thread_count=2)
            err = np.max(np.abs(phi.sum(axis=1)-cb.predict(abc[h],prediction_type="RawFormulaVal")))
            assert err<1e-6 and platt.coef_[0,0]>0
            history[-1].update(seed=seed,shap_error=err,platt_slope=platt.coef_[0,0])
            shap[h] += phi[:,:-1]/5
            for name,t,v,p in decisions(y[tune],full[target],z,15):
                if name in WEIGHTS:
                    hits[name][s,held] = (y[held]==0)&p[len(tune):]
                    cuts[name][s,held] = t
                for part,ix,sl in (("tune",tune,slice(len(tune))),("held",held,slice(len(tune),None))):
                    detail.append(dict(seed=seed,fold=k,part=part,budget=15,route=name,threshold=t,
                                       missing_fp=sum(~full[ix] & p[sl] & (y[ix]==0)),**stats(y[ix],p[sl],v[sl])))
        assert (seen==1).all()
        print("FP",seed,[int(hits[n][s].sum()) for n in WEIGHTS],flush=True)
    tables = explain(y,g,full,a,abc,scores,shap,hits,cuts)
    print("COHORT",tables["cohorts"],flush=True)
    for name,rows in dict(history=history,splits=splits,folds=detail,**tables).items():
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    cfg["seconds"] = time.monotonic()-start
    Path("hyperparameters.json").write_text(json.dumps(cfg,indent=2))
    print("DONE",cfg["seconds"],flush=True)


if __name__=="__main__":
    with threadpool_limits(limits=2):
        run()
