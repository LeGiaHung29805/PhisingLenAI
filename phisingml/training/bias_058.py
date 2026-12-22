"""Compare a train-only reweighting intervention with fixed 047 decisions."""
if "CFG" not in globals():
    import numpy as np
    from .stability_047 import WEIGHTS


def reweight(y,cell,w):
    size = np.bincount(cell,minlength=4)
    out = w.astype(float).copy()
    for label in (0,1):
        m = y==label
        n = np.bincount(cell[m],minlength=4)
        ratio = (size[cell[m]]/len(y))/(n[cell[m]]/m.sum())
        out[m] *= np.clip(np.sqrt(ratio),.5,4)
        out[m] *= w[m].sum()/out[m].sum()
        assert np.isclose(out[m].sum(),w[m].sum())
    assert np.isfinite(out).all() and (out>0).all()
    return out


def control(train,cal,target,y,cell,text,a,seed,k,weights,history):
    tick = time.monotonic()
    old = trial_weights("B",y[train],a[train])
    w = reweight(y[train],cell[train],old)
    for c in range(4):
        for label in (0,1):
            m = (cell[train]==c)&(y[train]==label)
            weights.append(dict(seed=seed,fold=k,https=c//2,root=c%2,label=label,n=m.sum(),
                                before=old[m].sum(),after=w[m].sum()))
    keep,tf,scaler,x = prepare(text[train],a[train])
    svm = LinearSVC(**CFG["svm"]).fit(x,y[train],sample_weight=w)
    assert svm.n_iter_ < svm.max_iter
    trees = ExtraTreesClassifier(**CFG["forest"]).fit(a[train],y[train],sample_weight=w)
    def raw(ix):
        return margins((keep,tf,scaler,svm,trees),text[ix],a[ix])
    lr = dict(candidates())["interaction"].fit(raw(cal),y[cal])
    p = lr.predict_proba(raw(target))[:,1]
    assert np.isfinite(p).all()
    history.append(dict(seed=seed,fold=k,trial="weighted",train=len(train),cal=len(cal),
                        svm_iter=svm.n_iter_,trees=len(trees.estimators_),b1_iter=lr[-1].n_iter_[0],
                        seconds=time.monotonic()-tick))
    return p


def fixed(p,q,full,cuts):
    base = p>=cuts["B1"]
    yield "B1",p,base
    for name,w in WEIGHTS.items():
        v = np.where(full,w*p+(1-w)*q,p)
        assert np.isfinite(v).all()
        yield name,v,np.where(full,v>=cuts[name],base)


def matched(side,strata,error):
    _,idx = np.unique(strata,axis=0,return_inverse=True)
    n = np.bincount(2*idx+side.astype(int),minlength=2*(1+idx.max())).reshape(-1,2)
    e = np.bincount(2*idx+side.astype(int),weights=error,minlength=n.size).reshape(-1,2)
    w = n.min(axis=1)
    take = w>0
    row = dict(n0=n[:,0].sum(),n1=n[:,1].sum(),covered0=n[take,0].sum(),covered1=n[take,1].sum(),
               mass=w.sum(),strata=take.sum())
    if take.any():
        left,right = np.average(e[take]/n[take],axis=0,weights=w[take])
        row.update(rate0=left,rate1=right,gap=right-left)
    return row


def run():
    start = time.monotonic()
    assert sklearn.__version__==CFG["sklearn"] and catboost.__version__==CFG["catboost"]
    cfg = dict(CFG,device="CPU",spec="6d0bdc0",cat_params=CB,lr=LR,platt_C=10000,interaction_C=10,
               weights=WEIGHTS,outer=5,partition=8,nonroot_positive=3,seeds=SEEDS[1:],
               fixed_cut_sha=CUT_SHA,original_budget=15,exponent=.5,clip=[.5,4])
    print("CONFIG",json.dumps(cfg),flush=True)
    y,g,full,text,a,abc = inputs()
    https,root = a[:,21]==1,a[:,3]==1
    cell = 2*https.astype(int)+root
    common = [np.digitize(a[:,1],[13,21]),a[:,4]>0,a[:,6]>0,full]
    axes = dict(https=(https,np.column_stack(common+[np.digitize(a[:,3],[2,11,31]),
                                                   np.digitize(a[:,5],[2,3])])),
                outside=(~root,np.column_stack(common+[https])))
    weights,history,splits,detail,metrics,slices,comparisons,changes = [],[],[],[],[],[],[],[]
    boundary = []
    for seed in SEEDS[1:]:
        seen = np.zeros(len(y),int)
        preds,scores = {},{}
        for k,learn,cal,tune,held in splits_for(g,seed):
            for role,ix in zip(("learn","cal","tune","held"),(learn,cal,tune,held)):
                splits.append(dict(seed=seed,fold=k,role=role,n=len(ix),groups=len(np.unique(g[ix])),
                                   sha256=hashlib.sha256(ix.astype("<i8").tobytes()).hexdigest()))
            target = np.r_[tune,held]
            z = fit_pair(learn,cal,target,4,y,full,text,a,abc,k,history)
            history[-1].update(seed=seed,trial="base")
            alt = control(learn,cal,target,y,cell,text,a,seed,k,weights,history)
            cuts = {name:CUTS[seed,k,name] for name in ("B1",*WEIGHTS)}
            # Reconstruct the old selection for diagnostics only. Both trials
            # still use the serialized constants below without any tolerance.
            for name,t,v,decision in decisions(y[tune],full[target],z,15):
                gap = t-cuts[name]
                row = dict(seed=seed,fold=k,route=name,delta=gap,recomputed=t,frozen=cuts[name])
                original = {n:d for n,_,d in fixed(z[:,0],z[:,1],full[target],cuts)}[name]
                changed = original!=decision
                row.update(tune_changes=changed[:len(tune)].sum(),held_changes=changed[len(tune):].sum(),
                           fp_changes=sum(changed & (y[target]==0)),
                           replay_tp=sum(decision[:len(tune)] & (y[tune]==1)),
                           replay_fp=sum(decision[:len(tune)] & (y[tune]==0)))
                boundary.append(row)
            seen[held] += 1
            for trial,p in (("base",z[:,0]),("weighted",alt)):
                for name,v,d in fixed(p,z[:,1],full[target],cuts):
                    preds.setdefault((trial,name),np.zeros(len(y),bool))[held] = d[len(tune):]
                    scores.setdefault((trial,name),np.zeros(len(y)))[held] = v[len(tune):]
                    for part,ix,s in (("tune",tune,slice(len(tune))),("held",held,slice(len(tune),None))):
                        detail.append(dict(seed=seed,fold=k,part=part,trial=trial,route=name,threshold=cuts[name],
                                           missing_fp=sum(~full[ix] & d[s] & (y[ix]==0)),**stats(y[ix],d[s],v[s])))
        assert (seen==1).all()
        for (trial,name),d in preds.items():
            key = dict(seed=seed,trial=trial,route=name)
            r = stats(y,d,scores[trial,name])
            metrics.append(dict(**key,**r))
            print("RESULT",seed,trial,name,r["tp"],r["fp"],flush=True)
            for c in range(4):
                m = cell==c
                slices.append(dict(**key,https=c//2,root=c%2,groups=len(np.unique(g[m])),
                                   neg_groups=len(np.unique(g[m&(y==0)])),**counts(y[m],d[m])))
                if trial=="weighted":
                    b = preds["base",name]
                    changes.append(dict(seed=seed,route=name,https=c//2,root=c%2,
                                        rescued=sum(m&(y==1)&~b&d),lost=sum(m&(y==1)&b&~d),
                                        fixed=sum(m&(y==0)&b&~d),added=sum(m&(y==0)&~b&d)))
            for axis,(side,strata) in axes.items():
                for label in (0,1):
                    m = y==label
                    comparisons.append(dict(**key,axis=axis,label=label,
                                            **matched(side[m],strata[m],d[m]!=label)))
    for name,rows in dict(history=history,splits=splits,folds=detail,metrics=metrics,slices=slices,
                          boundary=boundary,weights=weights,matched=comparisons,changes=changes).items():
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    cfg["seconds"] = time.monotonic()-start
    Path("hyperparameters.json").write_text(json.dumps(cfg,indent=2))
    print("DONE",cfg["seconds"],flush=True)


if __name__=="__main__":
    with threadpool_limits(limits=2):
        run()
