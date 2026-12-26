"""Feature-block ablation on the registered training pool and pilot folds."""
import numpy as np

URL79 = dict(https=[21],shape=[0,3,4,5,7,10,11,12,13,15,16,17],
             host=[1,2,6,8,9,14,18,19,20],risk=list(range(22,28)))
HTML79 = dict(dom=[28,29,44,45,46,49,50,51],form=list(range(30,36)),
              nav=[*range(36,44),47],identity=[48,*range(52,62)])


def remove79(a,cols):
    z = a.copy()
    z[:,cols] = 0
    return z


def changes79(y,b,d):
    return dict(fp_fixed=int(((y==0)&b&~d).sum()),fp_new=int(((y==0)&~b&d).sum()),
                tp_lost=int(((y==1)&b&~d).sum()),tp_new=int(((y==1)&~b&d).sum()))


def experiment79(env):
    start,cfg,train,X,Y,w,y,text,a,x,full,fixed,masks = (
        env[k] for k in "start cfg train X Y w y text a x full fixed masks".split())
    weights = weights77(w,Y,X,2)
    out = dict(history=[],folds=[],metrics=[],iterations=[])
    scores = dict(B1={},B3={})
    masks.pop("all")
    keys = ["ROOT",*URL79,"ngrams"]
    for key in keys:
        tick = time.monotonic()
        print("FIT B1",key,flush=True)
        numbers = remove79(X,URL79.get(key,[]))
        target = remove79(a,URL79.get(key,[]))
        if key=="ngrams":
            from scipy.sparse import csr_matrix
            scaler = StandardScaler().fit(numbers)
            matrix = csr_matrix(np.clip(scaler.transform(numbers),-5,5)*.12)
            keep = tf = None
        else:
            keep,tf,scaler,matrix = prepare(train,numbers)
        svm = LinearSVC(**CFG["svm"]).fit(matrix,Y,sample_weight=weights)
        assert svm.n_iter_<svm.max_iter
        del matrix
        trees = ExtraTreesClassifier(**CFG["forest"]).fit(numbers,Y,sample_weight=weights)
        bundle = keep,tf,scaler,svm,trees
        if key=="ngrams":
            z = csr_matrix(np.clip(scaler.transform(target),-5,5)*.12)
            raw = np.column_stack((svm.decision_function(z),trees.predict_proba(target)[:,1]))
        else:
            raw = margins(bundle,text,target)
        models,part = [],{}
        for (s,k),(learn,cal,h,cuts,q) in fixed.items():
            lr = dict(candidates())["interaction"].fit(raw[cal],y[cal])
            n = int(lr.steps[-1][1].n_iter_[0])
            assert n<2000
            p = lr.predict_proba(raw[h])[:,1]
            if key=="ROOT":
                for route in ("B1","W50"):
                    v,t = p.copy(),np.full(len(h),cuts["B1"])
                    if route=="W50":
                        v[full[h]] = .5*(v[full[h]]+q)
                        t[full[h]] = cuts[route]
                    r = report77(y[h],v,v>=t)
                    assert (cuts[route],r["tp"],r["fp"])==REF[s,k,route]
            part[s,k] = p[full[h]]
            models.append((s,k,lr,cuts))
            out["iterations"].append(dict(model="B1",block=key,seed=s,fold=k,cal_iter=n))
        scores["B1"][key] = part
        path = Path("url_"+key+"079.joblib")
        joblib.dump((key,bundle,models),path,compress=2)
        info = dict(model="B1",block=key,svm_iter=svm.n_iter_,trees=len(trees.estimators_),
                    sha256=digest(path),seconds=time.monotonic()-tick)
        out["history"].append(info)
        print("TRAINED",info,flush=True)
        del bundle,trees,svm,models
    scores["B3"]["ROOT"] = {pair:v[-1] for pair,v in fixed.items()}
    for key,cols in {**URL79,**HTML79}.items():
        tick = time.monotonic()
        matrix = remove79(x,cols)
        models,part = [],{}
        for (s,k),(learn,cal,h,cuts,q) in fixed.items():
            tr,ca,te = (i[full[i]] for i in (learn,cal,h))
            tree = catboost.CatBoostClassifier(**CB).fit(matrix[tr],y[tr])
            def logits(ix):
                return logit(np.clip(tree.predict_proba(matrix[ix])[:,1],1e-7,1-1e-7))[:,None]
            lr = LogisticRegression(**PL).fit(logits(ca),y[ca])
            assert lr.n_iter_[0]<PL["max_iter"]
            part[s,k] = lr.predict_proba(logits(te))[:,1]
            models.append((s,k,tree,lr,cuts))
            loss = tree.get_evals_result()["learn"]["Logloss"]
            out["iterations"].append(dict(model="B3",block=key,seed=s,fold=k,cal_iter=lr.n_iter_[0],
                                           cat_iter=tree.tree_count_,loss1=loss[0],loss90=loss[89],loss180=loss[-1]))
            if k==5:
                print("B3",key,s,k,tree.tree_count_,loss[-1],flush=True)
        scores["B3"][key] = part
        path = Path("html_"+key+"079.joblib")
        joblib.dump((key,models),path,compress=2)
        info = dict(model="B3",block=key,cat_iter=CB["iterations"],sha256=digest(path),seconds=time.monotonic()-tick)
        out["history"].append(info)
        print("TRAINED",info,flush=True)
    pairs = [("ROOT","ROOT","ROOT")]
    pairs += [("B1_"+b,b,"ROOT") for b in keys[1:]]
    pairs += [("B3_"+b,"ROOT",b) for b in scores["B3"] if b!="ROOT"]
    pairs += [("both_"+b,b,b) for b in URL79]
    assert len(pairs)==18
    for route in ("B1","B3","W50"):
        arms = pairs if route=="W50" else [(b,b,b) for b in scores[route]]
        for seed in SEEDS[1:]:
            for arm,b,c in arms:
                p = np.full(len(y),np.nan)
                d = np.zeros(len(y),bool)
                for k in range(1,6):
                    _,_,h,cuts,_ = fixed[seed,k]
                    h = h[full[h]]
                    if route=="W50":
                        v = .5*(scores["B1"][b][seed,k]+scores["B3"][c][seed,k])
                    else:
                        v = scores[route][arm][seed,k]
                    p[h] = v
                    d[h] = v>=cuts[route]
                    if arm=="ROOT" and k==1:
                        base = np.zeros(len(y),bool)
                    if arm=="ROOT":
                        base[h] = d[h]
                    for tag in ("html","https_root"):
                        ix = h[masks[tag][h]]
                        out["folds"].append(dict(route=route,arm=arm,seed=seed,fold=k,subset=tag,
                            threshold=cuts[route],**report77(y[ix],p[ix],d[ix]),**changes79(y[ix],base[ix],d[ix])))
                assert np.isfinite(p[full]).all()
                for tag,m in masks.items():
                    out["metrics"].append(dict(route=route,arm=arm,seed=seed,subset=tag,
                        **report77(y[m],p[m],d[m]),**changes79(y[m],base[m],d[m])))
    for name,rows in out.items():
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    cfg.update(seconds=time.monotonic()-start,pairs=pairs)
    Path("config079.json").write_text(json.dumps(cfg,indent=2))
    print("DONE",cfg["seconds"],flush=True)
