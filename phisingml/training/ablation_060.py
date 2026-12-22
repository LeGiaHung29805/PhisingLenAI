"""Paired OOF evaluation with immutable numerical cutoffs."""
if "CFG" not in globals():
    import numpy as np

NAV = (0,1,2,4,5)
FORM = tuple(i for i in range(6,21) if i != 11)
BLOCKS = dict(Navigation=NAV, Form=FORM, Combined=NAV+FORM)


def select(old, dom, rows, columns):
    seen = {v.tobytes() for v in old[rows].T}
    keep = []
    for i in columns:
        v = dom[rows,i]
        if v.min() != v.max() and v.tobytes() not in seen:
            seen.add(v.tobytes())
            keep.append(i)
    return keep


def paired(y, m, b, d):
    return dict(rescued=sum(m&(y==1)&~b&d), lost=sum(m&(y==1)&b&~d),
                fixed=sum(m&(y==0)&b&~d), added=sum(m&(y==0)&~b&d))


def cohorts(pred, y, g, full, cell):
    common = full & (y==1) & ~pred["base","B1"] & ~pred["base","B3"]
    persistent = common.all(axis=0)
    print("REPLAY",common.sum(axis=1),persistent.sum(),len(np.unique(g[persistent])),flush=True)
    misses, repeated = [], []
    for (trial,name), d in pred.items():
        b = pred["base",name]
        for c in range(-1,4):
            mask = cell>=0 if c==-1 else cell==c
            key = dict(trial=trial,route=name,cell=c)
            m = persistent & mask
            for n in (1,3,5):
                hit = m & (d.sum(axis=0)>=n)
                repeated.append(dict(**key,minimum=n,n=m.sum(),detected=hit.sum(),
                                     groups=len(np.unique(g[hit]))))
            for s,seed in enumerate(SEEDS[1:]):
                for cohort,ix in (("common",common[s]&mask),("persistent",m)):
                    misses.append(dict(**key,seed=seed,cohort=cohort,n=ix.sum(),
                                       detected=sum(d[s]&ix),**paired(y,ix,b[s],d[s])))
    return misses,repeated


def run():
    start = time.monotonic()
    assert sklearn.__version__==CFG["sklearn"] and catboost.__version__==CFG["catboost"]
    cfg = dict(CFG,device="CPU",spec="0a8a2f4",cat_params=CB,lr=LR,platt_C=10000,interaction_C=10,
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
            for c in range(4):
                m = eligible & (cell==c)
                slices.append(dict(**key,https=c//2,root=c%2,**counts(y[m],d[m]),**paired(y,m,b,d)))
    misses,repeated = cohorts(pred,y,g,full,cell)
    for name,rows in dict(history=history,splits=splits,folds=detail,metrics=metrics,slices=slices,
                          misses=misses,repeated=repeated).items():
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    cfg["seconds"] = time.monotonic()-start
    Path("hyperparameters.json").write_text(json.dumps(cfg,indent=2))
    print("DONE",cfg["seconds"],flush=True)


if __name__=="__main__":
    with threadpool_limits(limits=2):
        run()
