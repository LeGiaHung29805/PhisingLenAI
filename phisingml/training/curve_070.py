"""Two nested learning curves using only approved development rows."""
import numpy as np


def sizes70(groups):
    ends = np.flatnonzero(np.r_[groups[1:]!=groups[:-1],True])+1
    assert len(groups)>0 and len(np.unique(groups))==len(ends)
    sizes = {int(ends[np.searchsorted(ends,t)]):str(t) for t in (10000,30000,50000,100000) if t<=len(groups)}
    sizes[len(groups)] = "full"
    return sizes


def hash70(ix):
    return hashlib.sha256(ix.astype("<i8").tobytes()).hexdigest()


def scale70(bridge):
    path = lambda name: verified(name,LOCK["hashes"][name])
    data = np.load(path("split011.npz"),allow_pickle=False)
    splits = data["splits"]
    allowed = np.isin(splits,["train","calibration","validation"])
    y,g,old = [data[k][allowed] for k in ("labels","groups","pilot")]
    assert pd.Series(splits).groupby(data["groups"]).nunique().max()==1
    tr,ca,va = [np.flatnonzero(splits[allowed]==k) for k in ("train","calibration","validation")]
    partition(g,np.arange(len(y)),tr,ca,va)
    assert (len(tr),len(ca),len(va),sum(y[tr]),sum(y[va]))==(89827,3000,4000,22707,910)
    existing = old[old>=0]
    keys = np.load(verified("intl-keys.npz",PILOT["intl-keys.npz"]))
    pilot = np.flatnonzero(keys["splits"]=="train")
    loc = np.searchsorted(pilot,existing)
    assert len(loc)==7841 and np.array_equal(pilot[loc],existing)
    assert np.array_equal(bridge[loc],g[old>=0])
    assert np.array_equal(keys["labels"][existing],y[old>=0])
    assert not np.isin(g[np.r_[ca,va]],bridge).any()
    fresh = load_npz(path("lex011.npz"))[allowed[data["pilot"]<0]]
    combined = vstack((fresh,load_npz(verified("intl.npz",PILOT["intl.npz"]))[existing]),format="csr")
    positions = np.r_[np.flatnonzero(old<0),np.flatnonzero(old>=0)]
    a = np.load(path("numeric011.npy"),allow_pickle=False)[allowed]
    text,a = apply_patch(combined[np.argsort(positions)],a,patches(["dev020"]),np.ones(len(y),bool))
    pool = tr[~np.isin(g[tr],bridge)]
    assert (old[pool]<0).all() and not np.intersect1d(g[pool],bridge).size
    print("INVENTORY",len(tr),len(pool),len(np.unique(g[pool])),flush=True)
    return y,g,tr,ca,va,pool,text,a


def run():
    start = time.monotonic()
    assert sklearn.__version__==CFG["sklearn"] and catboost.__version__==CFG["catboost"]
    cfg = dict(CFG,device="CPU",spec="5fc00cb",cat_params=CB,lr=LR,platt_C=10000,
               weights=WEIGHTS,outer=5,partition=8,nonroot_positive=3,seeds=SEEDS[1:],
               fixed_cut_sha=CUT_SHA,b3_sha=B3_SHA,original_budget=15,bridge=BRIDGE,threshold022=CUT022)
    print("CONFIG",json.dumps(cfg),flush=True)
    y,g,full,text,a,abc = inputs()
    path = verified("phresh005.parquet",PILOT["phresh005.parquet"])
    assert signature(pd.read_parquet(path,filters=[("split","=","train")]))==BRIDGE["signature"]
    bridge = np.load(verified("groups070.npy",BRIDGE["sha256"]),allow_pickle=False)
    assert len(bridge)==len(y) and len(np.unique(bridge))==BRIDGE["groups"]
    merged = combined_groups(g,full,partitions65(full,abc[full])["dom"])
    assert len(np.unique(merged))==8590
    merged = combined_groups(merged,np.ones(len(y),bool),bridge)
    cfg["pilot_groups"] = len(np.unique(merged))
    labels,groups,tr,ca,va,pool,lex,num = scale70(bridge)
    cfg["pool"] = len(pool)
    history,metrics,folds,splits,fits = [],[],[],[],[]
    raw = {}
    for study,rows in (("scale",tr),("transfer",pool)):
        for n,level in sizes70(groups[rows]).items():
            tick = time.monotonic()
            ix = rows[:n]
            w = trial_weights("B",labels[ix],num[ix])
            keep,tf,scaler,x = prepare(lex[ix],num[ix])
            svm = LinearSVC(**CFG["svm"]).fit(x,labels[ix],sample_weight=w)
            assert svm.n_iter_<svm.max_iter
            trees = ExtraTreesClassifier(**CFG["forest"]).fit(num[ix],labels[ix],sample_weight=w)
            bundle = keep,tf,scaler,svm,trees
            if study=="scale":
                lr = dict(candidates())["interaction"].fit(margins(bundle,lex[ca],num[ca]),labels[ca])
                v = lr.predict_proba(margins(bundle,lex[va],num[va]))[:,1]
                values = stats(labels[va],v>=CUT022,v)
                metrics.append(dict(study=study,level=level,seed=42,route="B1",train=n,**values))
                print("SCALE",level,n,values["tp"],values["fp"],flush=True)
                if level=="full":
                    cfg["replay022"] = bool(values["tp"]==802 and values["fp"]==60)
            else:
                raw[level] = (n,margins(bundle,text,a))
            row = dict(study=study,level=level,train=n,positive=int(labels[ix].sum()),groups=len(np.unique(groups[ix])),
                       sha256=hash70(ix),features=int(keep.sum()),svm_iter=svm.n_iter_,trees=len(trees.estimators_),
                       seconds=time.monotonic()-tick)
            fits.append(row)
            print("FIT SCALE",row,flush=True)
            del bundle,x,trees,svm
    pd.DataFrame(fits).to_csv("fits.csv",index=False)
    pd.DataFrame(metrics).to_csv("scale.csv",index=False)
    del lex,num
    for seed in SEEDS[1:]:
        predictions,scores = {},{}
        seen = np.zeros(len(y),int)
        for k,learn,cal,tune,held in splits_for(merged,seed):
            blocks = learn,cal,tune,held
            for ids in (g,bridge):
                partition(ids,np.arange(len(y)),*blocks)
            for role,ix in zip(("learn","cal","tune","held"),blocks):
                splits.append(dict(seed=seed,fold=k,role=role,n=len(ix),sha256=hash70(ix)))
            seen[held] += 1
            base,_,_,_ = fit_pair(learn,cal,held,4,y,full,text,a,abc,k,history,full,full,"base")
            history[-1].update(seed=seed)
            cuts = {name:CUTS[seed,k,name] for name in ("B1","B3",*WEIGHTS)}
            for level in ["pilot",*raw]:
                if level=="pilot":
                    v,n = base[:,0],len(learn)
                else:
                    n,m = raw[level]
                    lr = dict(candidates())["interaction"].fit(m[cal],y[cal])
                    v = lr.predict_proba(m[held])[:,1]
                q = base[:,1]
                routes = list(fixed(v,q,full[held],cuts))
                if level=="pilot":
                    routes.append(("B3",q,q>=cuts["B3"]))
                for name,p,d in routes:
                    key = level,name
                    predictions.setdefault(key,np.zeros(len(y),bool))[held] = d
                    scores.setdefault(key,np.zeros(len(y)))[held] = p
                    use = full[held] if name=="B3" else np.ones(len(held),bool)
                    folds.append(dict(level=level,seed=seed,fold=k,route=name,threshold=cuts[name],
                                      train=n,**counts(y[held][use],d[use])))
        assert (seen==1).all()
        for (level,name),d in predictions.items():
            use = full if name=="B3" else np.ones(len(y),bool)
            values = stats(y[use],d[use],scores[level,name][use])
            metrics.append(dict(study="transfer",level=level,seed=seed,route=name,
                                train=raw[level][0] if level!="pilot" else None,**values))
            print("RESULT",seed,level,name,values["tp"],values["fp"],flush=True)
    for name,rows in dict(history=history,metrics=metrics,folds=folds,splits=splits).items():
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    cfg.update(seconds=time.monotonic()-start)
    Path("hyperparameters.json").write_text(json.dumps(cfg,indent=2,default=str))
    print("DONE",cfg["seconds"],flush=True)


if __name__=="__main__":
    with threadpool_limits(limits=2):
        run()
