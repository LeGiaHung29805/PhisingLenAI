"""Fixed B1, independent B3 changes and paired held decisions."""
BLOCKS68 = dict(base=(),url=(),heading=(0,),repeated=(1,),both=(0,1))


def run():
    start = time.monotonic()
    assert sklearn.__version__==CFG["sklearn"] and catboost.__version__==CFG["catboost"]
    cfg = dict(CFG,device="CPU",spec="d59d99c",cat_params=CB,lr=LR,platt_C=10000,
               weights=WEIGHTS,outer=5,partition=8,nonroot_positive=3,seeds=SEEDS[1:],
               fixed_cut_sha=CUT_SHA,b3_sha=B3_SHA,original_budget=15,axes=AXES,partitions=PARTITIONS,
               brands=BRAND68,blocks=BLOCKS68,balance="067 URL only for B3 in url arm")
    print("CONFIG",json.dumps(cfg),flush=True)
    y,g,full,text,a,abc = inputs()
    path = verified("phresh005.parquet",PILOT["phresh005.parquet"])
    assert signature(pd.read_parquet(path,filters=[("split","=","train")]))==AXES["signature"]==BRAND68["signature"]
    axes = np.load(verified("axes066.npy",AXES["sha256"]),allow_pickle=False)
    future,other,unknown = axes.T
    language = np.where(unknown,-1,other.astype(int))
    cell = 2*(a[:,21]==1).astype(int)+(a[:,3]==1)
    parts = partitions65(full,abc[full])
    merged = combined_groups(g,full,parts["dom"])
    assert len(np.unique(merged))==8590
    flags = np.load(verified("brands068.npy",BRAND68["sha256"]),allow_pickle=False)
    assert flags.shape==(len(y),2) and flags.dtype==np.int8
    assert (flags[~full]==-1).all() and np.isin(flags[full],[0,1]).all()
    assert flags[full].sum(0).tolist()==BRAND68["counts"]
    flags = flags.astype(abc.dtype)
    h,r = (flags==1).T
    slices = dict(all=np.ones(len(y),bool),heading=h,repeated=r,either=h|r,both=h&r,
                  neither=full&~(h|r),fallback=~full,conflict=full&(abc[:,61]>0),
                  https_path=cell==2,https_root=cell==3,http_path=cell==0,http_root=cell==1,
                  future=future,non_en=other,no_query=a[:,4]==0)
    coverage = []
    for key,m in slices.items():
        row = dict(subset=key,n=m.sum(),positive=y[m].sum(),groups=len(np.unique(merged[m])),
                   conflict=sum(m&slices["conflict"]),root_match=sum(m&full&(abc[:,52:56]>0).any(1)),
                   heading=sum(m&h),repeated=sum(m&r))
        coverage.append(row)
        print("COVERAGE",row,flush=True)
    pd.DataFrame(coverage).to_csv("coverage.csv",index=False)
    history,metrics,detail,splits = [],[],[],[]
    for seed in SEEDS[1:]:
        predictions,scores = {},{}
        seen = np.zeros(len(y),int)
        for k,tr,ca,tune,held in splits_for(merged,seed):
            partition(g,np.arange(len(y)),tr,ca,tune,held)
            for role,ix in zip(("learn","cal","tune","held"),(tr,ca,tune,held)):
                splits.append(dict(seed=seed,fold=k,role=role,n=len(ix),groups=len(np.unique(merged[ix])),
                                   sha256=hashlib.sha256(ix.astype("<i8").tobytes()).hexdigest()))
            seen[held] += 1
            target = np.r_[tune,held]
            base,_,_,_ = fit_pair(tr,ca,target,4,y,full,text,a,abc,k,history,language,cell,"base")
            history[-1].update(seed=seed,mode="base",columns=62)
            cuts = {name:CUTS[seed,k,name] for name in ("B1","B3",*WEIGHTS)}
            for mode,cols in BLOCKS68.items():
                keep = select(abc,flags,tr[full[tr]],cols)
                z = base
                if mode!="base":
                    tick = time.monotonic()
                    if keep or mode=="url":
                        x = np.column_stack((abc,flags[:,keep])) if keep else abc
                        wh = None
                        if mode=="url":
                            ix = tr[full[tr]]
                            wh = balance67(y[ix],language[ix],cell[ix],mode,None)
                        z,row = variant(x,y,tr,ca,target,full,base,wh)
                    else:
                        row = dict(cb_iter=0)
                    row.update(seed=seed,fold=k,mode=mode,columns=62+len(keep),kept=str(keep),
                               seconds=time.monotonic()-tick)
                    history.append(row)
                    print("FIT B3",row,flush=True)
                assert np.array_equal(z[:,0],base[:,0])
                routes = list(fixed(z[:,0],z[:,1],full[target],cuts))
                routes.append(("B3",z[:,1],z[:,1]>=cuts["B3"]))
                for name,v,d in routes:
                    if name=="B1" and mode!="base":
                        continue
                    predictions.setdefault((mode,name),np.zeros(len(y),bool))[held] = d[len(tune):]
                    scores.setdefault((mode,name),np.zeros(len(y)))[held] = v[len(tune):]
                    m = full[held] if name=="B3" else np.ones(len(held),bool)
                    detail.append(dict(seed=seed,fold=k,mode=mode,route=name,threshold=cuts[name],
                                       **counts(y[held][m],d[len(tune):][m])))
        assert (seen==1).all()
        for (mode,name),d in predictions.items():
            for key,subset in slices.items():
                use = subset & (full if name=="B3" else True)
                if not use.any():
                    continue
                values = stats(y[use],d[use],scores[mode,name][use]) if key=="all" else counts(y[use],d[use])
                metrics.append(dict(seed=seed,mode=mode,route=name,subset=key,**values,
                                    **paired(y,use,predictions["base",name],d)))
                if key=="all":
                    print("RESULT",seed,mode,name,values["tp"],values["fp"],flush=True)
    for name,rows in dict(history=history,metrics=metrics,folds=detail,splits=splits).items():
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    cfg.update(seconds=time.monotonic()-start)
    Path("hyperparameters.json").write_text(json.dumps(cfg,indent=2,default=str))
    print("DONE",cfg["seconds"],flush=True)


if __name__=="__main__":
    with threadpool_limits(limits=2):
        run()
