"""Paired B1 interventions with fixed pilot B3 predictions."""
import numpy as np
from sklearn.metrics import roc_auc_score, average_precision_score, f1_score

ARMS = {"BASE":(1,False),"ROOT":(2,False),"MASK":(1,True),"BOTH":(2,True)}


def features77(a,mask,flip=False):
    z = a.copy()
    if flip:
        z[:,21] = 1-z[:,21]
    if mask:
        z[:,21] = 0
    return z


def weights77(w,y,a,factor):
    root = (a[:,3]==1)&(a[:,5]==1)&(y==0)
    if factor==1:
        return w
    changed = np.where(root,w*factor,w)
    return changed/changed.mean()


def report77(y,p,d):
    pos = y==1
    tp,fp = int(d[pos].sum()),int(d[~pos].sum())
    r = dict(n=len(y),tp=tp,fp=fp,tn=int((~pos).sum())-fp,fn=int(pos.sum())-tp,
             precision=tp/(tp+fp) if tp+fp else None,
             recall=tp/pos.sum() if pos.any() else None,fpr=fp/(~pos).sum() if (~pos).any() else None)
    if pos.any() and (~pos).any():
        r.update(auc=roc_auc_score(y,p),ap=average_precision_score(y,p),macro_f1=f1_score(y,d,average="macro"))
    return r


def run77():
    start = time.monotonic()
    assert sklearn.__version__==CFG["sklearn"] and catboost.__version__==CFG["catboost"]
    cfg = dict(spec="e61f467",device="CPU",epochs=None,svm=CFG["svm"],forest=CFG["forest"],
               sklearn=sklearn.__version__,catboost=catboost.__version__,pool_sha=POOL_SHA,
               arms=ARMS,seeds=SEEDS[1:],calibrator=str(dict(candidates())["interaction"]),
               b3=PINS["folds075.joblib"],positive_nonroot=3,cut_policy="047",axes=AXES)
    print("CONFIG",json.dumps(cfg),flush=True)
    bridge = np.load(verified("groups070.npy",BRIDGE["sha256"]))
    y,g,full,text,a,x = inputs()
    merged = combined_groups(g,full,partitions65(full,x[full])["dom"])
    merged = combined_groups(merged,np.ones(len(y),bool),bridge)
    assert len(np.unique(merged))==8321
    labels,groups,_,_,_,pool,lex,num = scale70(bridge)
    assert len(pool)==77243 and hash70(pool)==POOL_SHA and not np.isin(groups[pool],bridge).any()
    train,X,Y = lex[pool],num[pool],labels[pool]
    del lex,num
    w = trial_weights("B",Y,X)
    cfg.update(train=len(Y),positive=int(Y.sum()),root_neg=int(((X[:,3]==1)&(Y==0)).sum()))
    future,other,unknown = np.load(verified("axes066.npy",AXES["sha256"])).T
    core = cells(a)[0]
    masks = dict(all=np.ones(len(y),bool),html=full,root=full&(a[:,3]==1),
                 early=full&~future,late=full&future,en=full&~other&~unknown,other=full&other)
    for i,key in enumerate(("http_root","http_path","https_root","https_path")):
        masks[key] = full&(core==i)
    bank = {(s,k):(cuts,tree,platt) for s,k,arm,cuts,_,tree,platt in
            joblib.load(verified("folds075.joblib",cfg["b3"])) if arm=="pilot"}
    assert len(bank)==25
    fixed = {}
    for seed in SEEDS[1:]:
        seen = np.zeros(len(y),int)
        for k,learn,cal,tune,h in splits_for(merged,seed):
            for role,ix in zip(("learn","cal","tune","held"),(learn,cal,tune,h)):
                assert hash70(ix)==SPLIT[seed,k,role]
            seen[h] += 1
            cuts,tree,platt = bank[seed,k]
            m = full[h]
            logits = logit(np.clip(tree.predict_proba(x[h[m]])[:,1],1e-7,1-1e-7))
            q = platt.predict_proba(logits[:,None])[:,1]
            assert cuts["B3"]==REF[seed,k,"B3"][0]
            r = report77(y[h[m]],q,q>=cuts["B3"])
            assert (r["tp"],r["fp"])==REF[seed,k,"B3"][1:]
            fixed[seed,k] = cal,h,cuts,q
        assert (seen==1).all()
    print("Verified 25 splits and B3",cfg["train"],cfg["root_neg"],flush=True)
    out = dict(history=[],folds=[],metrics=[],calibration=[])
    baseline = {}
    for arm,(factor,mask) in ARMS.items():
        tick = time.monotonic()
        numbers = features77(X,mask)
        weights = weights77(w,Y,X,factor)
        print("FIT",arm,"root",factor,"mask",mask,flush=True)
        keep,tf,scaler,matrix = prepare(train,numbers)
        svm = LinearSVC(**CFG["svm"]).fit(matrix,Y,sample_weight=weights)
        assert svm.n_iter_<svm.max_iter
        del matrix
        trees = ExtraTreesClassifier(**CFG["forest"]).fit(numbers,Y,sample_weight=weights)
        bundle = keep,tf,scaler,svm,trees
        raw = margins(bundle,text,features77(a,mask))
        flip = margins(bundle,text,features77(a,mask,True))
        if mask:
            assert np.array_equal(features77(a,mask),features77(a,mask,True))
            print("MASK max score drift",float(np.abs(raw-flip).max()),flush=True)
            np.testing.assert_allclose(raw,flip,rtol=0,atol=1e-14)
        history = dict(arm=arm,svm_iter=svm.n_iter_,trees=len(trees.estimators_),
                       fit_seconds=time.monotonic()-tick,weight_min=weights.min(),weight_max=weights.max())
        print("FITTED",history,flush=True)
        models = []
        for seed in SEEDS[1:]:
            scores = {r:np.full((len(y),3),np.nan) for r in ("B1","W50")}
            for k in range(1,6):
                cal,h,cuts,q = fixed[seed,k]
                lr = dict(candidates())["interaction"].fit(raw[cal],y[cal])
                models.append((seed,k,lr,cuts))
                it = int(lr.steps[-1][1].n_iter_[0])
                assert it<2000
                out["calibration"].append(dict(arm=arm,seed=seed,fold=k,iterations=it,n=len(cal)))
                p,f = [lr.predict_proba(v[h])[:,1] for v in (raw,flip)]
                for route,arr in scores.items():
                    cut,tp,fp = REF[seed,k,route]
                    assert cuts[route]==cut
                    batch = np.column_stack((p,f,np.full(len(h),cuts["B1"])))
                    if route=="W50":
                        batch[full[h],:2] = .5*(batch[full[h],:2]+q[:,None])
                        batch[full[h],2] = cut
                    arr[h] = batch
                    r = report77(y[h],batch[:,0],batch[:,0]>=batch[:,2])
                    if arm=="BASE":
                        assert (r["tp"],r["fp"])==(tp,fp)
                    out["folds"].append(dict(arm=arm,route=route,seed=seed,fold=k,threshold=cut,**r))
            for route,arr in scores.items():
                assert np.isfinite(arr).all()
                p,f,t = arr.T
                d = p>=t
                if arm=="BASE":
                    baseline[seed,route] = d
                b = baseline[seed,route]
                for tag,m in masks.items():
                    added = m&d&~b
                    lost = m&b&~d
                    r = report77(y[m],p[m],d[m])
                    out["metrics"].append(dict(arm=arm,route=route,seed=seed,subset=tag,
                        fp_fixed=int((y[lost]==0).sum()),fp_new=int((y[added]==0).sum()),
                        tp_lost=int(y[lost].sum()),tp_new=int(y[added].sum()),
                        flip_rate=float((d[m]!=(f[m]>=t[m])).mean()),**r))
                    if tag=="html":
                        print("OOF",arm,route,seed,"TP",r["tp"],"FP",r["fp"],"recall",r["recall"],"fpr",r["fpr"],flush=True)
        path = Path(arm+"077.joblib")
        joblib.dump((arm,bundle,models),path,compress=2)
        history.update(sha256=digest(path),seconds=time.monotonic()-tick)
        out["history"].append(history)
        for name,rows in out.items():
            pd.DataFrame(rows).to_csv(name+".csv",index=False)
        del bundle,trees,svm,tf,scaler
    cfg["seconds"] = time.monotonic()-start
    Path("config077.json").write_text(json.dumps(cfg,indent=2))
    print("DONE",cfg["seconds"],flush=True)
