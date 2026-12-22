"""Prespecified link bins and conditional diagnostics for held groups."""
if "CFG" not in globals():
    import numpy as np
    from .ablation_060 import NAV

BINS = (1,2,6,21,101)
EXTRA = ["has_target","link_bin","ratio_defined_or_minus_one"]
BLOCKS = dict(Navigation=NAV, add_usable_links=(4,), present=(21,), bins=(22,),
              raw_pair=(4,5), raw_split=(4,23), bin_pair=(22,5), bin_split=(22,23))


def encode(dom,full):
    count,ratio = dom[full,4],dom[full,5]
    assert (count>=0).all() and (count==np.floor(count)).all()
    assert ((ratio>=0)&(ratio<=1)).all() and (ratio[count==0]==0).all()
    out = np.full((len(full),3),np.nan,dtype=dom.dtype)
    out[full] = np.column_stack((count>0,np.digitize(count,BINS),np.where(count>0,ratio,-1)))
    return np.column_stack((dom,out))


def novel(dom,full,learn,held):
    seen = dom[learn[full[learn]],4]
    count = dom[held,4]
    return full[held] & (count>0) & ~np.isin(count,seen)


def run():
    names = INFO["names"]+EXTRA
    start = time.monotonic()
    assert sklearn.__version__==CFG["sklearn"] and catboost.__version__==CFG["catboost"]
    cfg = dict(CFG,device="CPU",spec="f5a3939",cat_params=CB,lr=LR,platt_C=10000,interaction_C=10,
               weights=WEIGHTS,outer=5,partition=8,nonroot_positive=3,seeds=SEEDS[1:],
               fixed_cut_sha=CUT_SHA,b3_sha=B3_SHA,original_budget=15,bins=BINS,extra=EXTRA,blocks=BLOCKS,dom=INFO)
    print("CONFIG",json.dumps(cfg),flush=True)
    y,g,full,text,a,abc = inputs()
    cell = 2*(a[:,21]==1).astype(int)+(a[:,3]==1)
    path = verified("phresh005.parquet",PILOT["phresh005.parquet"])
    assert signature(pd.read_parquet(path,filters=[("split","=","train")]))==INFO["signature"]
    assert json.loads(verified("dom059.json",META_SHA).read_bytes())==INFO
    dom = np.load(verified("dom059.npz",INFO["sha256"]),allow_pickle=False)["values"].astype(abc.dtype)
    assert dom.shape==(len(y),21) and np.isnan(dom[~full]).all() and np.isfinite(dom[full]).all()
    dom = encode(dom,full)
    history,splits,detail,metrics,slices = [],[],[],[],[]
    pred = {}
    edges, states = [], []
    masks = dict(all=np.ones(len(y),bool), missing=~full, usable=full&(dom[:,4]>0))
    for i in range(4):
        masks[names[i]] = full & (dom[:,i]==1)
    assert np.array_equal(masks["usable"],masks["internal_only"]|masks["has_external"])
    small = full & ((abc[:,28]<4096)|(abc[:,29]<20))
    useful = masks["usable"]
    masks.update(small=small, no_target=full&~useful, usable_large=useful&~small,
                 usable_small=useful&small, zero_small=full&~useful&small,
                 zero_large=full&~useful&~small, external_only=useful&(dom[:,5]==0))
    for i in range(len(BINS)+1):
        masks[f"bin_{i}"] = dom[:,22]==i
    for s,seed in enumerate(SEEDS[1:]):
        masks["unseen"] = np.zeros(len(y),bool)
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
            masks["unseen"][held] = novel(dom,full,learn,held)
            for trial in ("base",*BLOCKS):
                z = base
                if trial!="base":
                    t = time.monotonic()
                    keep = select(abc,dom,learn[full[learn]],BLOCKS[trial])
                    assert tuple(keep)==BLOCKS[trial]
                    x = np.column_stack((abc,dom[:,keep]))
                    z,h = variant(x,y,learn,cal,target,full,base)
                    history.append(dict(seed=seed,fold=k,trial=trial,seconds=time.monotonic()-t,
                                        extras="|".join(names[i] for i in keep),**h))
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
                assert np.array_equal(b[~full],d[~full])
                for state,mask in masks.items():
                    states.append(dict(**key,state=state,groups=len(np.unique(g[mask])),
                                       **counts(y[mask],d[mask]),**changes(y,g,mask,b,d)))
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
