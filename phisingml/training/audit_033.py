"""Fold-local protocol sensitivity for the frozen AVG decision rule."""
import numpy as np


def strata(x):
    root = x[:,3]==1
    host = x[:,1]
    path = x[:,3]
    parts = dict(all=np.ones(len(x),bool),short=(path>=2)&(path<=10),
                 medium=(path>10)&(path<=30),long=path>30,
                 query=x[:,4]>0,no_query=x[:,4]==0,
                 subdomain=x[:,6]>0,no_subdomain=x[:,6]==0,
                 host_short=host<=12,host_medium=(host>12)&(host<=20),host_long=host>20)
    for name,mask in (("https_other",(x[:,21]==1)&~root),("http_root",(x[:,21]==0)&root)):
        for key,m in parts.items():
            if name=="http_root" and key in ("short","medium","long"):
                continue
            yield (name,key),mask&m


def diagnose(store,f,fit,held,models,frozen,z,y,g,raw,old,new,expected):
    layer,cuts = frozen["AVG"]
    t = cuts["primary"]

    def score_avg(values):
        return layer.predict_proba(inputs("AVG",values))[:,1]

    def recalc(x):
        return triple(models,(old[held],new[held]),x)

    base = score_avg(z)
    assert np.array_equal(base>=t,expected)
    x = raw[held]
    alt = store["alt"][held]
    swap = recalc(alt)
    flag = x.copy()
    flag[:,21] = alt[:,21]
    variants = dict(both=swap,svm=np.column_stack([swap[:,:2],z[:,2]]),
                    trees=np.column_stack([z[:,:2],swap[:,2]]),flag=recalc(flag))
    decisions = {key:score_avg(val)>=t for key,val in variants.items()}
    train_masks = dict(strata(raw[fit]))
    for (target,part),mask in strata(x):
        for label in (0,1):
            subset = mask & (y[held]==label)
            errors = subset & ((base>=t)!=label)
            _,freq = np.unique(g[held][errors],return_counts=True)
            train = train_masks[target,part] & (y[fit]==label)
            row = dict(fold=f,target=target,part=part,label=label,fit=int(train.sum()),
                       fit_groups=len(np.unique(g[fit][train])),n=int(subset.sum()),
                       groups=len(np.unique(g[held][subset])),errors=int(errors.sum()),
                       error_groups=len(freq),max_errors=int(freq.max(initial=0)),
                       near=int(sum(errors & (abs(base-t)<=.05))))
            for key,p in decisions.items():
                row[key+"_fixed"] = int(sum(errors & (p==label)))
                row[key+"_new"] = int(sum(subset & ~errors & (p!=label)))
            row["both_only"] = int(sum(errors & (decisions["both"]==label)
                                       & (decisions["trees"]!=label) & (decisions["svm"]!=label)))
            store["diagnostics"].append(row)
            if part=="all":
                log("DIAG",row)
