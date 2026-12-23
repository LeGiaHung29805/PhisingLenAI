"""Fixed B1 plus a nested B3 learning curve on new HTML."""
import numpy as np


def sizes71(groups):
    ends = np.flatnonzero(np.r_[groups[1:]!=groups[:-1],True])+1
    assert len(groups)>0 and len(ends)==len(np.unique(groups))
    targets = (10000,30000,50000)
    sizes = {int(ends[np.searchsorted(ends,t)]):str(t) for t in targets if t<=len(groups)}
    sizes[len(groups)] = "full"
    return sizes


def fit71(labels,groups,pool,lex,num,text,a,abc,full):
    data = np.load(verified("html071.npz",HTML71["sha256"]),allow_pickle=False)
    x,ix,group,merged,y = (data[k] for k in ("x","ix","group","merged","y"))
    assert len(pool)==77243 and hash70(pool)==POOL_SHA
    assert x.shape==(HTML71["eligible"],62) and np.isfinite(x).all()
    assert len(np.unique(ix))==len(ix) and ix.min()>=0 and ix.max()<len(pool)
    assert np.array_equal(group,groups[pool[ix]]) and np.array_equal(y,labels[pool[ix]])
    assert pd.Series(merged).groupby(group).nunique().max()==1
    assert np.array_equal(x[:,1:3],num[pool[ix],1:3])
    tick = time.monotonic()
    w = trial_weights("B",labels[pool],num[pool])
    keep,tf,scaler,matrix = prepare(lex[pool],num[pool])
    svm = LinearSVC(**CFG["svm"]).fit(matrix,labels[pool],sample_weight=w)
    assert svm.n_iter_<svm.max_iter
    trees = ExtraTreesClassifier(**CFG["forest"]).fit(num[pool],labels[pool],sample_weight=w)
    raw = margins((keep,tf,scaler,svm,trees),text,a)
    info = dict(train=len(pool),svm_iter=svm.n_iter_,trees=len(trees.estimators_),seconds=time.monotonic()-tick)
    print("B1",info,flush=True)
    fits,scores = [],{}
    for n,level in sizes71(merged).items():
        tick = time.monotonic()
        assert len(np.intersect1d(merged[:n],merged[n:]))==0
        cb = catboost.CatBoostClassifier(**CB).fit(x[:n],y[:n])
        loss = cb.get_evals_result()["learn"]["Logloss"]
        logits = np.full((len(full),1),np.nan)
        logits[full,0] = logit(np.clip(cb.predict_proba(abc[full])[:,1],1e-7,1-1e-7))
        scores[level] = (n,logits)
        fits.append(dict(level=level,train=n,positive=int(y[:n].sum()),groups=len(np.unique(merged[:n])),
                         sha256=hash70(ix[:n]),cb_iter=cb.tree_count_,seconds=time.monotonic()-tick,
                         **{f"loss_{j}":loss[j-1] for j in (1,60,120,180)}))
        print("B3 FIT",fits[-1],flush=True)
    pd.DataFrame(fits).to_csv("fits.csv",index=False)
    return raw,scores,info


def run():
    start = time.monotonic()
    assert sklearn.__version__==CFG["sklearn"] and catboost.__version__==CFG["catboost"]
    cfg = dict(CFG,device="CPU",spec="deefe02",cat_params=CB,lr=LR,platt_C=10000,
               weights=WEIGHTS,outer=5,partition=8,nonroot_positive=3,seeds=SEEDS[1:],
               fixed_cut_sha=CUT_SHA,b3_sha=B3_SHA,original_budget=15,bridge=BRIDGE,html=HTML71)
    print("CONFIG",json.dumps(cfg),flush=True)
    y,g,full,text,a,abc = inputs()
    path = verified("phresh005.parquet",PILOT["phresh005.parquet"])
    assert signature(pd.read_parquet(path,filters=[("split","=","train")]))==BRIDGE["signature"]==HTML71["signature"]
    bridge = np.load(verified("groups070.npy",BRIDGE["sha256"]),allow_pickle=False)
    merged = combined_groups(g,full,partitions65(full,abc[full])["dom"])
    merged = combined_groups(merged,np.ones(len(y),bool),bridge)
    assert len(np.unique(merged))==8321
    labels,groups,tr,ca,va,pool,lex,num = scale70(bridge)
    raw,external,cfg["B1"] = fit71(labels,groups,pool,lex,num,text,a,abc,full)
    del lex,num
    history,metrics,folds,splits = [],[],[],[]
    all_rows = np.ones(len(y),bool)
    slices = dict(all=all_rows,https_root=(a[:,21]==1)&(a[:,3]==1),
                  https_path=(a[:,21]==1)&(a[:,3]>1),fallback=~full)
    for seed in SEEDS[1:]:
        predictions,scores = {},{}
        seen = np.zeros(len(y),int)
        for k,learn,cal,tune,held in splits_for(merged,seed):
            blocks = learn,cal,tune,held
            for ids in (g,bridge):
                partition(ids,np.arange(len(y)),*blocks)
            for role,rows in zip(("learn","cal","tune","held"),blocks):
                splits.append(dict(seed=seed,fold=k,role=role,n=len(rows),sha256=hash70(rows)))
            seen[held] += 1
            model = dict(candidates())["interaction"].fit(raw[cal],y[cal])
            p = model.predict_proba(raw[held])[:,1]
            base = np.column_stack((p,np.full(len(p),np.nan)))
            pilot,row = variant(abc,y,learn,cal,held,full,base,None)
            history.append(dict(seed=seed,fold=k,b1_iter=model[-1].n_iter_[0],**row))
            cuts = {name:CUTS[seed,k,name] for name in ("B1","B3",*WEIGHTS)}
            for level in ["pilot",*external]:
                if level=="pilot":
                    q,n = pilot[:,1],int(full[learn].sum())
                else:
                    n,logits = external[level]
                    ix = cal[full[cal]]
                    lr = LogisticRegression(C=10000,**LR).fit(logits[ix],y[ix])
                    q = np.full(len(held),np.nan)
                    q[full[held]] = lr.predict_proba(logits[held[full[held]]])[:,1]
                routes = list(fixed(p,q,full[held],cuts))
                routes.append(("B3",q,q>=cuts["B3"]))
                for name,v,d in routes:
                    if level!="pilot" and name=="B1":
                        continue
                    key = level,name
                    predictions.setdefault(key,np.zeros(len(y),bool))[held] = d
                    scores.setdefault(key,np.zeros(len(y)))[held] = v
                    use = full[held] if name=="B3" else all_rows[held]
                    folds.append(dict(level=level,seed=seed,fold=k,route=name,threshold=cuts[name],
                                      train_html=n,**counts(y[held][use],d[use])))
        assert (seen==1).all()
        for (level,name),d in predictions.items():
            for subset,mask in slices.items():
                use = mask & (full if name=="B3" else all_rows)
                if not use.any():
                    continue
                values = stats(y[use],d[use],scores[level,name][use]) if subset=="all" else counts(y[use],d[use])
                metrics.append(dict(level=level,seed=seed,route=name,subset=subset,**values,
                                    **paired(y,use,predictions["pilot",name],d)))
                if subset=="all":
                    print("RESULT",seed,level,name,values["tp"],values["fp"],flush=True)
    for name,rows in dict(history=history,metrics=metrics,folds=folds,splits=splits).items():
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    cfg.update(seconds=time.monotonic()-start)
    Path("hyperparameters.json").write_text(json.dumps(cfg,indent=2,default=str))
    print("DONE",cfg["seconds"],flush=True)


if __name__=="__main__":
    with threadpool_limits(limits=2):
        run()
