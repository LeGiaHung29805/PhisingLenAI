"""Sensitivity to calibration of decisions versus evaluation group mix."""
if "CFG" not in globals():
    import numpy as np
    from .stability_047 import decisions, WEIGHTS

REPS = 1000


def resample(g,rng,reps):
    _,idx = np.unique(g,return_inverse=True)
    sizes = np.bincount(idx)
    for _ in range(reps):
        picks = rng.integers(len(sizes),size=len(sizes))
        yield np.repeat(np.arange(len(idx)),np.bincount(picks,minlength=len(sizes))[idx])


def concentration(y,p,g):
    neg = y==0
    _,idx = np.unique(g[neg],return_inverse=True)
    n = np.bincount(idx)
    fp = np.bincount(idx[p[neg]],minlength=len(n))
    top = np.lexsort((n,-fp))[0]
    remain = n.sum()-n[top]
    return dict(neg_groups=len(n),fp_groups=np.count_nonzero(fp),max_fp=fp[top],
                top5_fp=np.sort(fp)[-5:].sum(),top_neg=n[top],
                fpr_without_top=(fp.sum()-fp[top])/remain if remain else np.nan,
                still_over=bool(remain and 50*(fp.sum()-fp[top])>=remain))


def describe(values):
    arr = np.asarray(values)
    row = dict(reps=len(arr),over=int(np.count_nonzero(50*arr[:,0]>=arr[:,1])))
    for name,v in zip(("fpr","recall","threshold","b1_threshold"),
                      (arr[:,0]/arr[:,1],arr[:,2]/arr[:,3],arr[:,4],arr[:,5])):
        for stat,value in zip(("lo","median","hi","sd"),[*np.quantile(v,[.025,.5,.975]),v.std(ddof=1)]):
            row[name+"_"+stat] = value
    return row


def diagnose(y,g,full,z,n,seed,k,reps=REPS):
    # First n positions are tuning rows. Only those labels enter decisions().
    streams = np.random.SeedSequence([48,seed,k]).spawn(2)
    a,b = (np.random.default_rng(s) for s in streams)
    held = np.arange(n,len(y))
    raw = {key:(t,v,p) for key,t,v,p in decisions(y[:n],full,z,15)}
    samples = {(name,mode):[] for name in WEIGHTS for mode in ("threshold","groups")}

    def save(name,mode,truth,p,t,base):
        pos = int(truth.sum())
        assert 0<pos<len(truth)
        tp = int(truth[p].sum())
        samples[name,mode].append((int(p.sum())-tp,len(truth)-pos,tp,pos,t,base))

    for ix in resample(g[:n],a,reps):
        block = np.concatenate((ix,held))
        for name,t,v,p in decisions(y[ix],full[block],z[block],15):
            assert 1000*p[:len(ix)][y[ix]==0].sum()<15*sum(y[ix]==0)
            if name=="B1":
                base = t
            else:
                save(name,"threshold",y[n:],p[len(ix):],t,base)
    for ix in resample(g[n:],b,reps):
        for name in WEIGHTS:
            t,_,p = raw[name]
            save(name,"groups",y[n:][ix],p[n:][ix],t,raw["B1"][0])
    return raw,[dict(seed=seed,fold=k,route=name,mode=mode,**describe(vals))
                for (name,mode),vals in samples.items()]


def run():
    start = time.monotonic()
    assert sklearn.__version__==CFG["sklearn"] and catboost.__version__==CFG["catboost"]
    cfg = dict(CFG,device="CPU",spec="f8890ac",cat_params=CB,lr=LR,platt_C=10000,
               interaction_C=10,weights=WEIGHTS,outer=5,partition=8,nonroot_positive=3,
               seeds=SEEDS[1:],budget_per_thousand=15,bootstrap=REPS,bootstrap_seed=48)
    print("CONFIG",json.dumps(cfg),flush=True)
    y,g,full,text,a,abc = inputs()
    history,splits,detail,sensitivity,errors,repeat = [],[],[],[],[],[]
    groups,index = np.unique(g,return_inverse=True)
    hits = {name:np.zeros(len(groups),int) for name in WEIGHTS}
    burden = {name:np.zeros(len(groups),int) for name in WEIGHTS}
    for seed in SEEDS[1:]:
        seen = np.zeros(len(y),int)
        for k,learn,cal,tune,held in splits_for(g,seed):
            print("SPLIT",seed,k,flush=True)
            for role,ix in zip(("learn","cal","tune","held"),(learn,cal,tune,held)):
                splits.append(dict(seed=seed,fold=k,role=role,n=len(ix),groups=len(np.unique(g[ix])),
                                   sha256=hashlib.sha256(ix.astype("<i8").tobytes()).hexdigest()))
            target = np.r_[tune,held]
            z = fit_pair(learn,cal,target,4,y,full,text,a,abc,k,history)
            history[-1].update(seed=seed)
            seen[held] += 1
            raw,rows = diagnose(y[target],g[target],full[target],z,len(tune),seed,k)
            sensitivity.extend(rows)
            for name,(t,v,p) in raw.items():
                for part,ix,s in (("tune",tune,slice(len(tune))),("held",held,slice(len(tune),None))):
                    detail.append(dict(seed=seed,fold=k,part=part,budget=15,route=name,threshold=t,
                                       missing_fp=sum(~full[ix] & p[s] & (y[ix]==0)),**stats(y[ix],p[s],v[s])))
                if name in WEIGHTS:
                    ph = p[len(tune):]
                    bad = held[(y[held]==0)&ph]
                    hits[name][np.unique(index[bad])] += 1
                    np.add.at(burden[name],index[bad],1)
                    errors.append(dict(seed=seed,fold=k,route=name,fp=len(bad),neg=sum(y[held]==0),
                                       **concentration(y[held],ph,g[held])))
                    print("RESULT",seed,k,name,len(bad),errors[-1]["max_fp"],flush=True)
        assert (seen==1).all()
    for name in WEIGHTS:
        for count in range(1,6):
            mask = hits[name]==count
            repeat.append(dict(route=name,appearances=count,groups=mask.sum(),fp=burden[name][mask].sum()))
    for name,rows in dict(history=history,splits=splits,folds=detail,sensitivity=sensitivity,
                          concentration=errors,recurrence=repeat).items():
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    cfg["seconds"] = time.monotonic()-start
    Path("hyperparameters.json").write_text(json.dumps(cfg,indent=2))
    print("DONE",cfg["seconds"],flush=True)


if __name__=="__main__":
    with threadpool_limits(limits=2):
        run()
