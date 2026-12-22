"""Evaluate page-level co-occurrence features with fixed group partitions."""
if "CFG" not in globals():
    import numpy as np

FEATURES = {
    "A": ("password_and_sensitive_field","sensitive_cross_action","sensitive_urgency"),
    "B": ("sensitive_brand_conflict","sensitive_missing_policy","sensitive_url_keyword"),
    "C": ("sensitive_redirect","sensitive_zero_external","sensitive_post_no_local_action"),
}


def interactions(x):
    if x.ndim!=2 or x.shape[1]!=62 or not np.isfinite(x).all():
        raise ValueError("Only complete 62-column B3 inputs")
    flag = x>0
    password,field = flag[:,32],flag[:,33]
    sensitive = password|field
    return {
        "A":np.column_stack((password&field,sensitive&flag[:,35],sensitive&flag[:,48])),
        "B":np.column_stack((sensitive&flag[:,61],sensitive&flag[:,46],sensitive&flag[:,26])),
        "C":np.column_stack((sensitive&(flag[:,42]|flag[:,43]),sensitive&(x[:,36]==0),
                             sensitive&flag[:,31]&~flag[:,56])),
    }


def passes(tp,fp,negative,before_tp,violations,before_violations):
    return tp>before_tp and 50*fp<negative and violations<=before_violations


def variant(x,y,train,cal,target,full,base):
    tr,ca,te = (i[full[i]] for i in (train,cal,target))
    cb = catboost.CatBoostClassifier(**CB).fit(x[tr],y[tr])
    def logits(ix):
        return logit(np.clip(cb.predict_proba(x[ix])[:,1],1e-7,1-1e-7))[:,None]
    lr = LogisticRegression(C=10000,**LR).fit(logits(ca),y[ca])
    z = base.copy()
    z[full[target],1] = lr.predict_proba(logits(te))[:,1]
    loss = cb.get_evals_result()["learn"]["Logloss"]
    return z,dict(cb_iter=cb.tree_count_,b3_iter=lr.n_iter_[0],html=len(tr),cal_html=len(ca),
                  **{f"loss_{i}":loss[i-1] for i in (1,60,120,180)})


def run():
    start = time.monotonic()
    assert sklearn.__version__==CFG["sklearn"] and catboost.__version__==CFG["catboost"]
    cfg = dict(CFG,device="CPU",spec="2e81781",cat_params=CB,lr=LR,platt_C=10000,
               interaction_C=10,weights=WEIGHTS,outer=5,partition=8,nonroot_positive=3,
               seeds=SEEDS[1:],budget_per_thousand=15,features=FEATURES)
    print("CONFIG",json.dumps(cfg),flush=True)
    y,g,full,text,a,abc = inputs()
    extras = interactions(abc[full])
    coverage,history,splits,detail,metrics,slices = [],[],[],[],[],[]
    allx = abc[full]
    for name,block in extras.items():
        for feat,v in zip(FEATURES[name],block.T):
            assert 0<v.sum()<len(v) and not np.any((allx==v[:,None]).all(axis=0))
            coverage.append(dict(block=name,feature=feat,n=len(v),present=v.sum(),
                                 positive=sum(v&(y[full]==1)),negative=sum(v&(y[full]==0))))
            allx = np.column_stack((allx,v))
    print("COVERAGE",coverage,flush=True)
    trials = ["base","A","B","C","ABC"]
    for seed in SEEDS[1:]:
        folds = []
        seen = np.zeros(len(y),int)
        for k,learn,cal,tune,held in splits_for(g,seed):
            for role,ix in zip(("learn","cal","tune","held"),(learn,cal,tune,held)):
                splits.append(dict(seed=seed,fold=k,role=role,n=len(ix),groups=len(np.unique(g[ix])),
                                   sha256=hashlib.sha256(ix.astype("<i8").tobytes()).hexdigest()))
            z = fit_pair(learn,cal,np.r_[tune,held],4,y,full,text,a,abc,k,history)
            history[-1].update(seed=seed,trial="base")
            folds.append((k,learn,cal,tune,held,z))
            seen[held] += 1
        assert (seen==1).all()
        results = {}
        for trial in trials:
            if trial!="base":
                x = np.full((len(y),62+3*len(trial)),np.nan,np.float32)
                x[full] = np.column_stack([abc[full]]+[extras[b] for b in trial])
            preds = {n:np.zeros(len(y),bool) for n in WEIGHTS}
            scores = {n:np.zeros(len(y)) for n in WEIGHTS}
            fail = dict.fromkeys(WEIGHTS,0)
            for k,learn,cal,tune,held,base in folds:
                target = np.r_[tune,held]
                z = base
                if trial!="base":
                    tick = time.monotonic()
                    z,hist = variant(x,y,learn,cal,target,full,base)
                    history.append(dict(seed=seed,trial=trial,fold=k,seconds=time.monotonic()-tick,**hist))
                for name,t,v,p in decisions(y[tune],full[target],z,15):
                    if name=="B1" and trial!="base":
                        continue
                    if name in WEIGHTS:
                        preds[name][held] = p[len(tune):]
                        scores[name][held] = v[len(tune):]
                    for part,ix,sl in (("tune",tune,slice(len(tune))),("held",held,slice(len(tune),None))):
                        r = stats(y[ix],p[sl],v[sl])
                        if part=="tune":
                            assert 1000*r["fp"]<15*sum(y[ix]==0)
                        elif name in WEIGHTS:
                            fail[name] += int(50*r["fp"]>=sum(y[ix]==0))
                        detail.append(dict(seed=seed,fold=k,part=part,budget=15,trial=trial,route=name,threshold=t,
                                           missing_fp=sum(~full[ix] & p[sl] & (y[ix]==0)),**r))
            for name,p in preds.items():
                r = stats(y,p,scores[name])
                metrics.append(dict(seed=seed,trial=trial,route=name,violations=fail[name],**r))
                print("RESULT",seed,trial,name,r["tp"],r["fp"],fail[name],flush=True)
                if name=="W25":
                    results[trial] = (r["tp"],r["fp"],fail[name])
                for https in (0,1):
                    for root in (0,1):
                        m = (a[:,21]==https)&((a[:,3]==1)==root)
                        slices.append(dict(seed=seed,trial=trial,route=name,https=https,root=root,**counts(y[m],p[m])))
            if seed==47 and trial=="ABC":
                bt,_,bf = results["base"]
                selected = "".join(b for b in FEATURES if passes(*results[b][:2],sum(y==0),bt,results[b][2],bf))
                cfg["screen"] = selected
                if len(selected)==2:
                    trials.append(selected)
                print("SELECTED",selected,flush=True)
    for name,rows in dict(history=history,splits=splits,folds=detail,metrics=metrics,
                          coverage=coverage,slices=slices).items():
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    cfg["seconds"] = time.monotonic()-start
    Path("hyperparameters.json").write_text(json.dumps(cfg,indent=2))
    print("DONE",cfg["seconds"],flush=True)


if __name__=="__main__":
    with threadpool_limits(limits=2):
        run()
