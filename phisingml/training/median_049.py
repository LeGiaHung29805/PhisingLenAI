"""Paired evaluation of guarded bootstrap median thresholds."""
if "CFG" not in globals():
    import numpy as np
    from .diagnosis_048 import resample, REPS
    from .stability_047 import decisions, WEIGHTS


def guard(median,negative,limit):
    assert limit>=0 and np.isfinite(median) and np.isfinite(negative).all()
    if np.count_nonzero(negative>=median)<=limit:
        return median
    return np.nextafter(float(np.sort(negative)[-limit-1]),np.inf)


def thresholds(y,g,full,z,seed,k,reps=REPS):
    rng = np.random.default_rng(np.random.SeedSequence([48,seed,k]).spawn(2)[0])
    draws = {name:[] for name in ("B1",*WEIGHTS)}
    for ix in resample(g,rng,reps):
        for name,t,_,_ in decisions(y[ix],full[ix],z[ix],15):
            draws[name].append(t)
    med = {name:float(np.median(ts)) for name,ts in draws.items()}
    neg = y==0
    limit = (15*int(neg.sum())-1)//1000
    final = {"B1":guard(med["B1"],z[neg,0],limit)}
    remaining = limit-int(np.count_nonzero(z[neg & ~full,0]>=final["B1"]))
    both = z[neg & full]
    for name,w in WEIGHTS.items():
        final[name] = guard(med[name],w*both[:,0]+(1-w)*both[:,1],remaining)
    return med,final


def run():
    start = time.monotonic()
    assert sklearn.__version__==CFG["sklearn"] and catboost.__version__==CFG["catboost"]
    cfg = dict(CFG,device="CPU",spec="c000bcc",cat_params=CB,lr=LR,platt_C=10000,
               interaction_C=10,weights=WEIGHTS,outer=5,partition=8,nonroot_positive=3,
               seeds=SEEDS[1:],budget_per_thousand=15,bootstrap=REPS,bootstrap_seed=48)
    print("CONFIG",json.dumps(cfg),flush=True)
    y,g,full,text,a,abc = inputs()
    history,splits,detail,metrics,repeat,changes = [],[],[],[],[],[]
    groups,index = np.unique(g,return_inverse=True)
    keys = [(method,name) for method in ("original","median") for name in ("B1",*WEIGHTS)]
    hits = {key:np.zeros(len(groups),int) for key in keys}
    burden = {key:np.zeros(len(groups),int) for key in keys}
    for seed in SEEDS[1:]:
        seen = np.zeros(len(y),int)
        preds = {key:np.zeros(len(y),bool) for key in keys}
        scores = {name:np.zeros(len(y)) for name in ("B1",*WEIGHTS)}
        for k,learn,cal,tune,held in splits_for(g,seed):
            print("SPLIT",seed,k,flush=True)
            for role,ix in zip(("learn","cal","tune","held"),(learn,cal,tune,held)):
                splits.append(dict(seed=seed,fold=k,role=role,n=len(ix),groups=len(np.unique(g[ix])),
                                   sha256=hashlib.sha256(ix.astype("<i8").tobytes()).hexdigest()))
            target = np.r_[tune,held]
            z = fit_pair(learn,cal,target,4,y,full,text,a,abc,k,history)
            history[-1].update(seed=seed)
            seen[held] += 1
            n = len(tune)
            med,final = thresholds(y[tune],g[tune],full[tune],z[:n],seed,k)
            fallback = z[:,0]>=final["B1"]
            for name,t,v,p in decisions(y[tune],full[target],z,15):
                scores[name][held] = v[n:]
                new = np.where(full[target],v>=final[name],fallback)
                for method,raw,u,decision in (("original",t,t,p),("median",med[name],final[name],new)):
                    preds[method,name][held] = decision[n:]
                    for part,ix,s in (("tune",tune,slice(n)),("held",held,slice(n,None))):
                        r = stats(y[ix],decision[s],v[s])
                        if part=="tune":
                            assert 1000*r["fp"]<15*sum(y[ix]==0)
                        detail.append(dict(seed=seed,fold=k,part=part,budget=15,method=method,route=name,
                                           raw=raw,threshold=u,adjusted=u>raw,
                                           missing_fp=sum(~full[ix] & decision[s] & (y[ix]==0)),**r))
        assert (seen==1).all()
        for key,p in preds.items():
            method,name = key
            assert np.array_equal(p[~full],preds[method,"B1"][~full])
            bad = index[(y==0)&p]
            hits[key][np.unique(bad)] += 1
            np.add.at(burden[key],bad,1)
            for part,m in (("all",seen==1),("html",full),("missing",~full)):
                row = dict(seed=seed,method=method,route=name,part=part,**stats(y[m],p[m],scores[name][m]))
                metrics.append(row)
                if part=="all":
                    print("RESULT",seed,method,name,row["tp"],row["fp"],flush=True)
        for name in scores:
            old,new = preds["original",name],preds["median",name]
            changes.append(dict(seed=seed,route=name,rescued=sum((y==1)&new&~old),lost=sum((y==1)&old&~new),
                                fixed=sum((y==0)&old&~new),added=sum((y==0)&new&~old)))
    for key in keys:
        method,name = key
        for count in range(1,6):
            mask = hits[key]==count
            repeat.append(dict(method=method,route=name,appearances=count,groups=mask.sum(),
                               fp=burden[key][mask].sum(),also_persistent_original=sum(mask & (hits["original",name]==5))))
    for name,rows in dict(history=history,splits=splits,folds=detail,metrics=metrics,
                          changes=changes,recurrence=repeat).items():
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    cfg["seconds"] = time.monotonic()-start
    Path("hyperparameters.json").write_text(json.dumps(cfg,indent=2))
    print("DONE",cfg["seconds"],flush=True)


if __name__=="__main__":
    with threadpool_limits(limits=2):
        run()
