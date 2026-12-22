"""Paired, fixed-cut stress tests. No language or date input to the models."""


def allowed66(group,excluded):
    import numpy as np
    return ~np.isin(group,group[excluded])


def run():
    start = time.monotonic()
    assert sklearn.__version__==CFG["sklearn"] and catboost.__version__==CFG["catboost"]
    cfg = dict(CFG,device="CPU",spec="686d3b1",cat_params=CB,lr=LR,platt_C=10000,
               weights=WEIGHTS,outer=5,partition=8,nonroot_positive=3,seeds=SEEDS[1:],
               fixed_cut_sha=CUT_SHA,b3_sha=B3_SHA,original_budget=15,axes=AXES,partitions=PARTITIONS)
    print("CONFIG",json.dumps(cfg),flush=True)
    y,g,full,text,a,abc = inputs()
    path = verified("phresh005.parquet",PILOT["phresh005.parquet"])
    assert signature(pd.read_parquet(path,filters=[("split","=","train")]))==INFO["signature"]==AXES["signature"]
    axes = np.load(verified("axes066.npy",AXES["sha256"]),allow_pickle=False)
    assert axes.shape==(len(y),3) and axes.dtype==bool and axes.sum(axis=0).tolist()==AXES["counts"]
    future,other,unknown = axes.T
    assert not (other&unknown).any()
    parts = partitions65(full,abc[full])
    merged = combined_groups(g,full,parts["dom"])
    assert len(np.unique(merged))==8590
    for key in ("html","visible","dom"):
        assert pd.Series(merged[full]).groupby(parts[key]).nunique().max()==1
    all_rows = np.ones(len(y),bool)
    slices = dict(all=all_rows,query=a[:,4]>0,no_query=a[:,4]==0,subdomain=a[:,6]>0,
                  risk_tld=a[:,25]>0,external=full&(abc[:,36]>0),zero=full&(abc[:,36]==0),fallback=~full)
    cohorts = dict(pilot=all_rows,future=future,non_en=other)
    history,metrics,detail,splits = [],[],[],[]
    for seed in SEEDS[1:]:
        for mode,exclude in dict(base=~all_rows,future=future,non_en=other|unknown).items():
            keep = allowed66(merged,exclude)
            predictions,scores = {},{}
            seen = np.zeros(len(y),int)
            for k,learn,cal,tune,held in splits_for(merged,seed):
                partition(g,np.arange(len(y)),learn,cal,tune,held)
                tr,ca = learn[keep[learn]],cal[keep[cal]]
                assert not exclude[np.r_[tr,ca]].any()
                for role,ix in zip(("learn","cal","tune","held"),(tr,ca,tune,held)):
                    splits.append(dict(mode=mode,seed=seed,fold=k,role=role,n=len(ix),positive=int(y[ix].sum()),
                                       groups=len(np.unique(merged[ix])),
                                       sha256=hashlib.sha256(ix.astype("<i8").tobytes()).hexdigest()))
                seen[held] += 1
                target = np.r_[tune,held]
                z,_,_,_ = fit_pair(tr,ca,target,4,y,full,text,a,abc,k,history)
                history[-1].update(seed=seed,mode=mode)
                cuts = {name:CUTS[seed,k,name] for name in ("B1","B3",*WEIGHTS)}
                routes = list(fixed(z[:,0],z[:,1],full[target],cuts))
                routes.append(("B3",z[:,1],z[:,1]>=cuts["B3"]))
                for name,v,d in routes:
                    predictions.setdefault(name,np.zeros(len(y),bool))[held] = d[len(tune):]
                    scores.setdefault(name,np.zeros(len(y)))[held] = v[len(tune):]
                    for cohort,mask in cohorts.items():
                        if mode not in ("base",cohort):
                            continue
                        m = mask[held] & (full[held] if name=="B3" else True)
                        detail.append(dict(seed=seed,fold=k,mode=mode,cohort=cohort,route=name,
                                           threshold=cuts[name],**counts(y[held][m],d[len(tune):][m])))
            assert (seen==1).all()
            for name,d in predictions.items():
                for cohort,mask in cohorts.items():
                    if mode not in ("base",cohort):
                        continue
                    for key,subset in slices.items():
                        use = mask & subset & (full if name=="B3" else True)
                        if not use.any():
                            continue
                        values = stats(y[use],d[use],scores[name][use]) if key=="all" else counts(y[use],d[use])
                        metrics.append(dict(seed=seed,mode=mode,cohort=cohort,route=name,subset=key,**values))
                        if key=="all":
                            print("RESULT",seed,mode,cohort,name,values["tp"],values["fp"],flush=True)
    for name,rows in dict(history=history,metrics=metrics,folds=detail,splits=splits).items():
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    cfg.update(seconds=time.monotonic()-start)
    Path("hyperparameters.json").write_text(json.dumps(cfg,indent=2,default=str))
    print("DONE",cfg["seconds"],flush=True)


if __name__=="__main__":
    with threadpool_limits(limits=2):
        run()
