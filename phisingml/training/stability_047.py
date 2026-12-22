"""Fixed fusion under repeated grouped splits. Seed zero denotes replay."""
if "CFG" not in globals():
    import numpy as np
    from sklearn.model_selection import GroupKFold
    from .fusion_046 import partition, cut

SEEDS = (0,47,147,247,347,447)
BUDGETS = (15,20)
WEIGHTS = {"W25":.25,"W50":.5}


def splits_for(g,seed):
    rows = np.arange(len(g))

    def split(ix,n,s):
        cv = GroupKFold(n,shuffle=True,random_state=s) if seed else GroupKFold(n)
        return cv.split(ix,groups=g[ix])

    for k,(pool,held) in enumerate(split(rows,5,seed),1):
        inner = iter(split(pool,8,seed+k))
        cal,tune = (pool[next(inner)[1]] for _ in range(2))
        learn = np.setdiff1d(pool,np.r_[cal,tune])
        partition(g,rows,learn,cal,tune,held)
        yield k,learn,cal,tune,held


def decisions(labels,full,z,b):
    n = len(labels)
    f = full[:n]
    budget = (b*int(sum(labels==0))-1)//1000
    p = z[:,0]
    t = cut(labels,p[:n],budget)
    base = p>=t
    remaining = budget-int(sum(base[:n] & ~f & (labels==0)))
    yield "B1",t,p,base
    for name,w in WEIGHTS.items():
        v = np.where(full,w*p+(1-w)*z[:,1],p)
        u = cut(labels[f],v[:n][f],remaining)
        pred = np.where(full,v>=u,base)
        assert sum(pred[:n] & (labels==0)) <= budget
        yield name,u,v,pred


def stats(y,p,v):
    r = counts(y,p)
    bins = np.minimum((v*10).astype(int),9)
    return dict(**r,precision=r["tp"]/max(1,r["tp"]+r["fp"]),
                macro_f1=f1_score(y,p,average="macro"),ap=average_precision_score(y,v),
                auc=roc_auc_score(y,v),brier=brier_score_loss(y,v),
                ece=np.abs(np.bincount(bins,weights=v-y)).sum()/len(y),
                pass80=5*r["tp"]>=4*sum(y) and 50*r["fp"]<sum(y==0))


def run():
    start = time.monotonic()
    assert sklearn.__version__==CFG["sklearn"] and catboost.__version__==CFG["catboost"]
    cfg = dict(CFG,device="CPU",spec="1439d9b",cat_params=CB,lr=LR,platt_C=10000,
               interaction_C=10,weights=WEIGHTS,outer=5,partition=8,nonroot_positive=3,
               seeds=SEEDS,budgets_per_thousand=BUDGETS)
    print("CONFIG",json.dumps(cfg),flush=True)
    y,g,full,text,a,abc = inputs()
    history,splits,detail,metrics = [],[],[],[]
    for seed in SEEDS:
        seen = np.zeros(len(y),int)
        predictions,scores = {},{}
        for k,learn,cal,tune,held in splits_for(g,seed):
            print("SPLIT",seed,k,flush=True)
            for role,ix in zip(("learn","cal","tune","held"),(learn,cal,tune,held)):
                splits.append(dict(seed=seed,fold=k,role=role,n=len(ix),groups=len(np.unique(g[ix])),
                                   positives=y[ix].sum(),html=full[ix].sum(),
                                   sha256=hashlib.sha256(ix.astype("<i8").tobytes()).hexdigest()))
            target = np.r_[tune,held]
            z = fit_pair(learn,cal,target,4,y,full,text,a,abc,k,history)
            history[-1].update(seed=seed)
            seen[held] += 1
            for b in BUDGETS:
                for name,t,v,p in decisions(y[tune],full[target],z,b):
                    predictions.setdefault((b,name),np.zeros(len(y),bool))[held] = p[len(tune):]
                    scores.setdefault(name,np.zeros(len(y)))[held] = v[len(tune):]
                    for part,ix,s in (("tune",tune,slice(len(tune))),("held",held,slice(len(tune),None))):
                        r = stats(y[ix],p[s],v[s])
                        if part=="tune":
                            assert 1000*r["fp"] < b*sum(y[ix]==0)
                        detail.append(dict(seed=seed,fold=k,part=part,budget=b,route=name,threshold=t,
                                           missing_fp=sum(~full[ix] & p[s] & (y[ix]==0)),**r))
        assert (seen==1).all()
        for (b,name),p in predictions.items():
            assert np.array_equal(p[~full],predictions[b,"B1"][~full])
            for part,m in (("all",seen==1),("html",full),("missing",~full)):
                row = dict(seed=seed,budget=b,route=name,part=part,**stats(y[m],p[m],scores[name][m]))
                metrics.append(row)
                if part=="all":
                    print("RESULT",seed,b,name,row["tp"],row["fp"],flush=True)
    for name,rows in dict(metrics=metrics,history=history,splits=splits,folds=detail).items():
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    cfg["seconds"] = time.monotonic()-start
    Path("hyperparameters.json").write_text(json.dumps(cfg,indent=2))
    print("DONE",cfg["seconds"],flush=True)


if __name__=="__main__":
    with threadpool_limits(limits=2):
        run()
