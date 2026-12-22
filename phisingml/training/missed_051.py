"""Common misses on HTML-covered positives and column audit."""
if "CFG" not in globals():
    import numpy as np
    import pandas as pd
    from .persistent_050 import repeat_groups, match, profile


def audit(x,y,names):
    assert np.isfinite(x).all()
    corr = pd.DataFrame(x).corr(method="spearman").abs().to_numpy()
    rows = []
    for i,name in enumerate(names):
        v = x[:,i]
        rows.append(dict(feature=name,n=len(v),unique=len(np.unique(v)),nonzero=np.count_nonzero(v),
                         low=v.min(),high=v.max(),positive_mean=v[y==1].astype(float).mean(),
                         negative_mean=v[y==0].astype(float).mean(),
                         duplicate="|".join(names[j] for j in range(i) if np.array_equal(v,x[:,j])),
                         correlated="|".join(names[j] for j in range(i) if corr[i,j]>=.95)))
    return rows


def analyze(y,g,full,a,abc,z,shap,hits):
    _,idx = np.unique(g,return_inverse=True)
    common = hits["both"]
    cases,_ = repeat_groups(common,idx)
    _,ever = repeat_groups(hits["either"],idx)
    # Treat only eligible phishing as targets for 050's matched-group helper.
    eligible = (y==1)&full
    pairs = match(idx,(~eligible).astype(int),full,common.sum(axis=0),cases,~ever)
    assert len(pairs)>0
    rows,features = [],[]
    for s,seed in enumerate(SEEDS[1:]):
        row = dict(seed=seed,positive=eligible.sum(),missing_positive=sum((y==1)&~full),
                   **{n:m[s].sum() for n,m in hits.items()})
        for n in WEIGHTS:
            row[n+"_missing"] = sum(hits[n][s]&~full)
            row[n+"_common"] = sum(hits[n][s]&common[s])
        rows.append(row)
    cohorts = []
    for count in range(1,6):
        counts = np.stack([np.bincount(idx[m],minlength=idx.max()+1)>0 for m in common]).sum(axis=0)
        cohorts.append(dict(times=count,groups=sum(counts==count),rows=sum(common.sum(axis=0)==count),
                            same_row_groups=len(np.unique(idx[common.sum(axis=0)==count])),
                            matched=len(pairs) if count==5 else None))
    print("COHORT",cohorts[-1],flush=True)
    def add(v,names,kind):
        profile("joint_fn",pairs,v,names,kind,features)
    add(a.astype(float),NAMES[:28],"canonical_url")
    add(abc.astype(float),NAMES,"raw_b3")
    add((abc>0).astype(float),NAMES,"present")
    add(z.mean(axis=0),["p_b1","p_b3"],"scores")
    add(shap,NAMES,"shap")
    add(np.column_stack([shap[:,l:r].sum(axis=1) for l,r in ((0,28),(28,52),(52,62))]),
        ["url","html","consistency"],"shap_block")
    return dict(misses=rows,cohorts=cohorts,profiles=features)


def run():
    start = time.monotonic()
    assert sklearn.__version__==CFG["sklearn"] and catboost.__version__==CFG["catboost"]
    cfg = dict(CFG,device="CPU",spec="e6472ea",cat_params=CB,lr=LR,platt_C=10000,
               interaction_C=10,weights=WEIGHTS,outer=5,partition=8,nonroot_positive=3,
               seeds=SEEDS[1:],budget_per_thousand=15)
    print("CONFIG",json.dumps(cfg),flush=True)
    y,g,full,text,a,abc = inputs()
    history,splits,detail = [],[],[]
    shape = (5,len(y))
    hits = {name:np.zeros(shape,bool) for name in (*WEIGHTS,'both','either','b1','b3')}
    independent = []
    scores = np.full((*shape,2),np.nan)
    shap = np.zeros_like(abc,dtype=float)
    shap[~full] = np.nan
    for s,seed in enumerate(SEEDS[1:]):
        seen = np.zeros(len(y),int)
        for k,learn,cal,tune,held in splits_for(g,seed):
            print("SPLIT",seed,k,flush=True)
            for role,ix in zip(("learn","cal","tune","held"),(learn,cal,tune,held)):
                splits.append(dict(seed=seed,fold=k,role=role,n=len(ix),groups=len(np.unique(g[ix])),
                                   sha256=hashlib.sha256(ix.astype("<i8").tobytes()).hexdigest()))
            target = np.r_[tune,held]
            z,cb,platt = fit_pair(learn,cal,target,4,y,full,text,a,abc,k,history)
            seen[held] += 1
            scores[s,held] = z[len(tune):]
            h = held[full[held]]
            phi = cb.get_feature_importance(catboost.Pool(abc[h]),type="ShapValues",thread_count=2)
            err = np.max(np.abs(phi.sum(axis=1)-cb.predict(abc[h],prediction_type="RawFormulaVal")))
            assert err<1e-6 and platt.coef_[0,0]>0
            history[-1].update(seed=seed,shap_error=err,platt_slope=platt.coef_[0,0])
            shap[h] += phi[:,:-1]/5
            ca,hh = full[tune],full[held]
            b3cut = cut(y[tune][ca],z[:len(tune),1][ca],(15*int(sum(y[tune][ca]==0))-1)//1000)
            for name,t,v,p in decisions(y[tune],full[target],z,15):
                if name in WEIGHTS:
                    hits[name][s,held] = (y[held]==1)&~p[len(tune):]
                else:
                    pos = hh & (y[held]==1)
                    left = pos & ~p[len(tune):]
                    right = pos & (z[len(tune):,1]<b3cut)
                    hits["b1"][s,held],hits["b3"][s,held] = left,right
                    hits["both"][s,held],hits["either"][s,held] = left&right,left|right
                    for part,ix,mask,v3 in (("tune",tune,ca,z[:len(tune),1]),("held",held,hh,z[len(tune):,1])):
                        r = stats(y[ix][mask],v3[mask]>=b3cut,v3[mask])
                        if part=="tune":
                            assert 1000*r["fp"]<15*(r["fp"]+r["tn"])
                        independent.append(dict(seed=seed,fold=k,part=part,threshold=b3cut,**r))
                for part,ix,sl in (("tune",tune,slice(len(tune))),("held",held,slice(len(tune),None))):
                    detail.append(dict(seed=seed,fold=k,part=part,budget=15,route=name,threshold=t,
                                       missing_fp=sum(~full[ix] & p[sl] & (y[ix]==0)),**stats(y[ix],p[sl],v[sl])))
        assert (seen==1).all()
        print("FN",seed,{n:int(m[s].sum()) for n,m in hits.items()},flush=True)
    tables = analyze(y,g,full,a,abc,scores,shap,hits)
    tables["b3"] = independent
    tables["audit"] = audit(abc[full],y[full],NAMES)
    for name,rows in dict(history=history,splits=splits,folds=detail,**tables).items():
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    cfg["seconds"] = time.monotonic()-start
    Path("hyperparameters.json").write_text(json.dumps(cfg,indent=2))
    print("DONE",cfg["seconds"],flush=True)


if __name__=="__main__":
    with threadpool_limits(limits=2):
        run()
