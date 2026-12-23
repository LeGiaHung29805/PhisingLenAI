"""Held-only attribution of W50 errors. No row identifiers leave the job."""
import numpy as np
import pandas as pd


def strata72(a,x):
    return (((np.digitize(a[:,3],[16,48])*2+(a[:,5]>=2))*2+
             (a[:,4]>0))*3+np.digitize(x[:,28],[4096,65536]))


def controls72(mask,group,eligible,y,times):
    independent = eligible & ~np.isin(group,group[mask])
    return [mask,independent & (y==1) & (times==0),independent & (y==0)]


def audit72(y,g,a,x,full,decisions,gaps):
    b1,b3,w,large = np.array(decisions).transpose(1,0,2)
    pos = (a[:,21]==1)&(a[:,3]>1)&(y==1)
    times = (~w).sum(0)
    assert pos.sum()==1585 and times[pos].sum()==2192
    joint = (~b1 & ~b3).all(0)&full
    dist,errors = [],[]
    for i in range(6):
        m = pos & (times==i)
        dist.append(dict(misses=i,rows=m.sum(),groups=len(np.unique(g[m])),
                         missing_html=sum(m&~full),both_always=sum(m&joint),
                         still_five=sum(m&(~large).all(0)),full_misses=(~large[:,m]).sum()))
    for s,seed in enumerate(SEEDS[1:]):
        for key,m in dict(all=pos,persistent=pos&(times==5)).items():
            fn = m & ~w[s]
            diff = np.array(gaps)[s]
            assert (diff[fn&full]>0).all()
            errors.append(dict(seed=seed,subset=key,fn=fn.sum(),fallback=sum(fn&~full),
                               both_miss=sum(fn&full&~b1[s]&~b3[s]),
                               b1_only_hit=sum(fn&full&b1[s]&~b3[s]),
                               b3_only_hit=sum(fn&full&~b1[s]&b3[s]),
                               both_hit=sum(fn&full&b1[s]&b3[s]),
                               near=sum(fn&full&(diff<=.05)),median_gap=np.median(diff[fn&full]),
                               rescued_full=sum(fn&large[s]),lost_full=sum(m&w[s]&~large[s])))
    pd.DataFrame(dist).to_csv("frequency.csv",index=False)
    pd.DataFrame(errors).to_csv("errors.csv",index=False)
    print("ERRORS",dist,flush=True)
    dom = np.load(verified("dom059.npz",INFO["sha256"]),allow_pickle=False)["values"]
    brand = np.load(verified("brands068.npy",BRAND68["sha256"]),allow_pickle=False)
    assert INFO["signature"]==BRAND68["signature"]==HTML71["signature"]
    assert dom.shape==(len(y),21) and np.isnan(dom[~full]).all() and np.isfinite(dom[full]).all()
    assert brand.shape==(len(y),2) and (brand[~full]==-1).all()
    assert brand[full].sum(0).tolist()==BRAND68["counts"]
    z = {k:x[:,j] for j,k in enumerate(NAMES)}
    z.update({"dom_"+k:dom[:,j] for j,k in enumerate(INFO["names"])})
    z.update({"brand_"+k:brand[:,j] for j,k in enumerate(BRAND68["names"])})
    request = (dom[:,11]>0)|(dom[:,10]>0)
    conflict = (brand==1).any(1)
    thin = (x[:,28]<4096)|(x[:,29]<20)|(x[:,51]<1)|(x[:,49]<.01)
    z.update(thin=thin,request=request,conflict=conflict,
             request_conflict=request&conflict,request_no_links=request&(dom[:,4]==0),
             no_request_no_conflict=~request&~conflict,
             rich_unflagged=~thin&~request&~conflict,
             form_no_sensitive=(x[:,30]>0)&~request,has_query=a[:,4]>0)
    eligible = full&(a[:,21]==1)&(a[:,3]>1)
    strata = strata72(a,x)
    results,support = [],[]
    for label,mask in dict(persistent=pos&full&(times==5),joint=pos&joint&(times==5)).items():
        sets = controls72(mask,g,eligible,y,times)
        common = set.intersection(*(set(strata[m]) for m in sets))
        for method in ("raw","matched","group"):
            if method!="raw" and not common:
                continue
            ws = [m.astype(float) for m in sets] if method=="raw" else weights(g,strata,sets,method=="group")
            names = ("miss","hit","legit")
            for name,v in zip(names,ws):
                support.append(dict(cohort=label,method=method,arm=name,n=sum(v>0),
                                    groups=len(np.unique(g[v>0])),strata=len(np.unique(strata[v>0]))))
            if any(v.sum()==0 for v in ws):
                continue
            for feature,values in z.items():
                means = {name:np.average(values[v>0],weights=v[v>0]) for name,v in zip(names,ws)}
                results.append(dict(cohort=label,method=method,feature=feature,**means))
    pd.DataFrame(support).to_csv("support.csv",index=False)
    pd.DataFrame(results).to_csv("signals.csv",index=False)
