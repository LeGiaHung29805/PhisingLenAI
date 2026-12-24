"""Pilot ablations and post-fit error slices for experiment 073."""
import numpy as np
import pandas as pd


def blocks73(blocks):
    cols = {}
    start = 0
    for name,labels in blocks.items():
        cols[name] = list(range(start,start+len(labels)))
        start += len(labels)
    return {"pilot":[],**cols,"combined":list(range(start))}


def rates73(y,g,use,d):
    rates = {}
    for label,name in [(1,"group_recall"),(0,"group_fpr")]:
        mask = use & (y==label)
        rates[name] = pd.Series(d[mask]).groupby(g[mask]).mean().mean() if mask.any() else None
    return rates


def study73(y,g,a,x,full,raw,decisions,cfg):
    z = np.load(verified("context073.npy",DATA73["sha256"]),allow_pickle=False)
    axes = np.load(verified("axes066.npy",AXES["sha256"]),allow_pickle=False)
    assert axes.shape==(len(y),3) and axes.dtype==bool and axes.sum(0).tolist()==AXES["counts"]
    assert AXES["signature"]==DATA73["signature"]==HTML71["signature"]
    names = sum(DATA73["blocks"].values(),[])
    assert z.shape==(len(y),len(names)) and np.isnan(z[~full]).all() and np.isfinite(z[full]).all()
    assert (z[full]>0).sum(0).tolist()==DATA73["counts"]
    blocks = blocks73(DATA73["blocks"])
    cfg.update(context=DATA73,blocks=blocks)
    print("CONTEXT",json.dumps(DATA73),flush=True)
    history,folds,metrics = [],[],[]
    outputs = []
    for seed in SEEDS[1:]:
        pred = {}
        seen = np.zeros(len(y),int)
        for k,learn,cal,tune,held in splits_for(g,seed):
            partition(g,np.arange(len(y)),learn,cal,tune,held)
            seen[held] += 1
            model = dict(candidates())["interaction"].fit(raw[cal],y[cal])
            p = model.predict_proba(raw[held])[:,1]
            base = np.column_stack((p,np.full(len(p),np.nan)))
            cuts = {name:CUTS[seed,k,name] for name in ("B1","B3",*WEIGHTS)}
            for arm,cols in blocks.items():
                matrix = np.column_stack((x,z[:,cols])) if cols else x
                result,row = variant(matrix,y,learn,cal,held,full,base,None)
                history.append(dict(seed=seed,fold=k,arm=arm,features=matrix.shape[1],**row))
                q = result[:,1]
                for name,v,d in [*fixed(p,q,full[held],cuts),("B3",q,q>=cuts["B3"])]:
                    if name=="B1":
                        continue
                    use = full[held] if name=="B3" else np.ones(len(held),bool)
                    pred.setdefault((arm,name),np.zeros(len(y),bool))[held] = d
                    folds.append(dict(seed=seed,fold=k,arm=arm,route=name,threshold=cuts[name],
                                      **counts(y[held][use],d[use])))
        assert (seen==1).all()
        outputs.append(pred)
        for arm in blocks:
            print("RESULT",seed,arm,"W50",counts(y,pred[arm,"W50"]),flush=True)
    # Labels and 072 errors define reporting masks only after all predictions exist.
    b1,b3,w,_ = np.array(decisions).transpose(1,0,2)
    path = (a[:,21]==1)&(a[:,3]>1)
    misses = (y==1)&path&(~w).all(0)
    joint = misses&full&(~b1 & ~b3).all(0)
    dom = np.load(verified("dom059.npz",INFO["sha256"]),allow_pickle=False)["values"]
    brand = np.load(verified("brands068.npy",BRAND68["sha256"]),allow_pickle=False)
    request = (dom[:,11]>0)|(dom[:,10]>0)
    # Context omits template/noscript nodes. Keep the unmodified 059 mask for the 072 cohorts.
    cfg["sensitive_disagreements_059"] = int(sum(request!=(z[:,names.index("sensitive")]>0)))
    thin = (x[:,28]<4096)|(x[:,29]<20)|(x[:,51]<1)|(x[:,49]<.01)
    rich = misses&full&~thin&~request&~(brand==1).any(1)
    assert (misses.sum(),joint.sum(),rich.sum(),sum(~full))==(343,209,99,102)
    _,other,unknown = axes.T
    slices = dict(all=np.ones(len(y),bool),https_path=path,https_root=(a[:,21]==1)&(a[:,3]==1),
                  query=a[:,4]>0,no_query=a[:,4]==0,path_no_query=path&(a[:,4]==0),
                  english=~other&~unknown,other=other,unknown=unknown,missing=~full,
                  persistent=misses,joint=joint,unflagged=rich,request=request,
                  legit_login=(y==0)&((z[:,names.index("login")]>0)|(z[:,names.index("local_login")]>0)))
    coverage = []
    for subset,mask in slices.items():
        for label in [0,1]:
            m = mask & (y==label)
            if m.any():
                coverage.append(dict(subset=subset,label=label,n=m.sum(),html=sum(m&full),
                                     groups=len(np.unique(g[m])),**dict(zip(names,(z[m]>0).sum(0)))))
    for seed,pred in zip(SEEDS[1:],outputs):
        for (arm,name),d in pred.items():
            base = pred["pilot",name]
            if name!="B3":
                assert np.array_equal(base[~full],d[~full])
            for subset,mask in slices.items():
                use = mask&full if name=="B3" else mask
                if use.any():
                    metrics.append(dict(seed=seed,arm=arm,route=name,subset=subset,
                                        **counts(y[use],d[use]),**paired(y,use,base,d),
                                        **rates73(y,g,use,d)))
    for key,table in dict(content_folds=folds,content_metrics=metrics,content_fits=history,coverage=coverage).items():
        pd.DataFrame(table).to_csv(key+".csv",index=False)
