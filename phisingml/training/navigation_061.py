"""Single additions and leave-one-out tests, with matched held diagnostics."""
if "CFG" not in globals():
    import numpy as np
    from .ablation_060 import NAV, paired


def design(names):
    blocks = {"Navigation":NAV}
    for i in NAV:
        blocks["add_"+names[i]] = (i,)
        blocks["drop_"+names[i]] = tuple(j for j in NAV if j!=i)
    return blocks


def changes(y,g,mask,b,d):
    delta = d.astype(int)-b.astype(int)
    row = paired(y,mask,b,d)
    for label,key in enumerate(("fp","tp")):
        m = mask & (y==label)
        _,ix = np.unique(g[m],return_inverse=True)
        net = np.bincount(ix,weights=delta[m])
        row[key+"_up"] = sum(net>0)
        row[key+"_down"] = sum(net<0)
        row[key+"_max_abs"] = np.max(np.abs(net),initial=0)
    return row


def boundary(y,old,now,cut):
    neg = y==0
    near = np.abs(old-cut)<=.02
    up = neg & (old<cut) & (now>=cut)
    down = neg & (old>=cut) & (now<cut)
    return dict(near=sum(neg&near),added=up.sum(),fixed=down.sum(),
                near_added=sum(up&near),near_fixed=sum(down&near))


def run():
    BLOCKS = design(INFO["names"])
    start = time.monotonic()
    assert sklearn.__version__==CFG["sklearn"] and catboost.__version__==CFG["catboost"]
    cfg = dict(CFG,device="CPU",spec="7407b1f",cat_params=CB,lr=LR,platt_C=10000,interaction_C=10,
               weights=WEIGHTS,outer=5,partition=8,nonroot_positive=3,seeds=SEEDS[1:],
               fixed_cut_sha=CUT_SHA,b3_sha=B3_SHA,original_budget=15,blocks=BLOCKS,dom=INFO)
    print("CONFIG",json.dumps(cfg),flush=True)
    y,g,full,text,a,abc = inputs()
    cell = 2*(a[:,21]==1).astype(int)+(a[:,3]==1)
    path = verified("phresh005.parquet",PILOT["phresh005.parquet"])
    assert signature(pd.read_parquet(path,filters=[("split","=","train")]))==INFO["signature"]
    assert json.loads(verified("dom059.json",META_SHA).read_bytes())==INFO
    dom = np.load(verified("dom059.npz",INFO["sha256"]),allow_pickle=False)["values"].astype(abc.dtype)
    assert dom.shape==(len(y),21) and np.isnan(dom[~full]).all() and np.isfinite(dom[full]).all()
    history,splits,detail,metrics,slices = [],[],[],[],[]
    pred = {}
    edges, states = [], []
    masks = dict(all=np.ones(len(y),bool), missing=~full, usable=full&(dom[:,4]>0))
    for i in range(4):
        masks[INFO["names"][i]] = full & (dom[:,i]==1)
    assert np.array_equal(masks["usable"],masks["internal_only"]|masks["has_external"])
    for s,seed in enumerate(SEEDS[1:]):
        seen = np.zeros(len(y),int)
        scores = {}
        for k,learn,cal,tune,held in splits_for(g,seed):
            for role,ix in zip(("learn","cal","tune","held"),(learn,cal,tune,held)):
                splits.append(dict(seed=seed,fold=k,role=role,n=len(ix),groups=len(np.unique(g[ix])),
                                   sha256=hashlib.sha256(ix.astype("<i8").tobytes()).hexdigest()))
            target = np.r_[tune,held]
            base = fit_pair(learn,cal,target,4,y,full,text,a,abc,k,history)
            history[-1].update(seed=seed,trial="base")
            cuts = {name:CUTS[seed,k,name] for name in ("B1","B3",*WEIGHTS)}
            seen[held] += 1
            for trial in ("base",*BLOCKS):
                z = base
                if trial!="base":
                    t = time.monotonic()
                    keep = select(abc,dom,learn[full[learn]],BLOCKS[trial])
                    assert tuple(keep)==BLOCKS[trial]
                    x = np.column_stack((abc,dom[:,keep]))
                    z,h = variant(x,y,learn,cal,target,full,base)
                    history.append(dict(seed=seed,fold=k,trial=trial,seconds=time.monotonic()-t,
                                        extras="|".join(INFO["names"][i] for i in keep),**h))
                print("FIT",history[-1],flush=True)
                routes = list(fixed(z[:,0],z[:,1],full[target],cuts))
                routes.append(("B3",z[:,1],z[:,1]>=cuts["B3"]))
                for name,v,d in routes:
                    if name=="B1" and trial!="base":
                        continue
                    if name=="W25":
                        if trial=="base":
                            ref = v[:len(tune)].copy()
                        edges.append(dict(seed=seed,fold=k,trial=trial,
                                          **boundary(y[tune],ref,v[:len(tune)],cuts[name])))
                    key = trial,name
                    pred.setdefault(key,np.zeros((5,len(y)),bool))[s,held] = d[len(tune):]
                    scores.setdefault(key,np.zeros(len(y)))[held] = v[len(tune):]
                    for part,ix,sl in (("tune",tune,slice(len(tune))),("held",held,slice(len(tune),None))):
                        m = full[ix] if name=="B3" else np.ones(len(ix),bool)
                        detail.append(dict(seed=seed,fold=k,part=part,trial=trial,route=name,
                                           threshold=cuts[name],**stats(y[ix][m],d[sl][m],v[sl][m])))
        assert (seen==1).all()
        for (trial,name),v in scores.items():
            key = dict(seed=seed,trial=trial,route=name)
            d,b = pred[trial,name][s],pred["base",name][s]
            eligible = full if name=="B3" else np.ones(len(y),bool)
            r = stats(y[eligible],d[eligible],v[eligible])
            metrics.append(dict(**key,**r))
            print("RESULT",seed,trial,name,r["tp"],r["fp"],flush=True)
            if name=="W25":
                # Orient both differences as with-feature minus without-feature.
                before,after = (d,pred["Navigation",name][s]) if trial.startswith("drop_") else (b,d)
                assert np.array_equal(before[~full],after[~full])
                for state,mask in masks.items():
                    states.append(dict(**key,state=state,n=mask.sum(),positives=y[mask].sum(),
                                       **changes(y,g,mask,before,after)))
            for c in range(4):
                m = eligible & (cell==c)
                slices.append(dict(**key,https=c//2,root=c%2,**counts(y[m],d[m]),**paired(y,m,b,d)))
    misses,repeated = cohorts(pred,y,g,full,cell)
    for name,rows in dict(history=history,splits=splits,folds=detail,metrics=metrics,slices=slices,
                          misses=misses,repeated=repeated,edges=edges,states=states).items():
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    cfg["seconds"] = time.monotonic()-start
    Path("hyperparameters.json").write_text(json.dumps(cfg,indent=2))
    print("DONE",cfg["seconds"],flush=True)


if __name__=="__main__":
    with threadpool_limits(limits=2):
        run()
