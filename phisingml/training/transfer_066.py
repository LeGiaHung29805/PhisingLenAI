"""External URLs and bidirectional hostname-only development controls."""
import joblib
if "CUTS" not in globals():
    import numpy as np
    from sklearn.metrics import confusion_matrix


def intervals(y,d,g):
    _,ix = np.unique(g,return_inverse=True)
    ix = ix.ravel()
    n = ix.max()+1
    counts = np.stack([np.bincount(ix,weights=x,minlength=n)
                       for x in (y*d,y,(1-y)*d,1-y)],axis=1)
    rng = np.random.default_rng(66)
    draws = np.vstack([counts[rng.integers(n,size=(10,n))].sum(axis=1) for _ in range(100)])
    result = {}
    for j,key in ((0,"recall"),(2,"fpr")):
        valid = draws[:,j+1]>0
        if valid.any():
            result[key+"_lo"],result[key+"_hi"] = np.quantile(draws[valid,j]/draws[valid,j+1],[.025,.975])
    return result


def measure(y,d,p,g):
    tn,fp,fn,tp = confusion_matrix(y,d,labels=[0,1]).ravel()
    r = dict(n=len(y),groups=len(np.unique(g)),tp=tp,fp=fp,tn=tn,fn=fn,
             recall=tp/(tp+fn) if tp+fn else None,fpr=fp/(fp+tn) if fp+tn else None)
    if tp+fn and fp+tn:
        r.update(metrics(y,d,p,np.ones(len(y))))
    return r


def record(rows,arm,target,y,d,p,g,a,host=False,allowed=None):
    masks = dict(all=np.ones(len(y),bool),subdomain=a[:,2 if host else 6]>0,
                 risk_tld=a[:,7 if host else 25]>0)
    if host:
        masks.update(candidate=allowed)
    else:
        masks.update(no_query=a[:,4]==0,query=a[:,4]>0,https_path=(a[:,21]==1)&(a[:,3]>1),
                     http_root=(a[:,21]==0)&(a[:,3]==1))
    for key,m in masks.items():
        if m.any():
            row = dict(arm=arm,target=target,part=key,**measure(y[m],d[m],p[m],g[m]))
            if key in ("all","candidate"):
                row.update(intervals(y[m],d[m],g[m]))
                print("RESULT",arm,target,key,row["tp"],row["fp"],flush=True)
            if target=="rmit":
                row["fp"]=row["tn"]=None
            rows.append(row)


def outside(rows):
    ROOT["hashes"].update(PATCH)
    bundle = joblib.load(verified(B1["artifact"],B1["sha256"]))
    cut = B1["threshold"]
    assert bundle["thresholds"]["b1"]==cut and bundle["policy_sha"]==B1["policy_sha"]
    lookup = patches(["outside020","reverse020"])
    for tag in ("rmit","uci"):
        data = np.load(verified(tag+"017-keys.npz",EXT[tag+"017-keys.npz"]))
        y,g = data["labels"].astype(int),data["groups"]
        assert set(data["splits"])=={"external"}
        assert (len(y),y.sum(),len(np.unique(g)))==dict(uci=(179171,59277,161923),rmit=(178,178,176))[tag]
        text = load_npz(verified(tag+"017.npz",EXT[tag+"017.npz"]))
        a = np.load(verified(tag+"017.npy",EXT[tag+"017.npy"]))
        text,a = apply_patch(text,a,lookup,np.ones(len(y),bool))
        p = bundle["logistic"].predict_proba(margins(bundle["b1"],text,a))[:,1]
        assert np.isfinite(p).all()
        record(rows,"B1_022",tag,y,p>=cut,p,g,a)
        pd.DataFrame(rows).to_csv("external.csv",index=False)


def transfer():
    cfg = dict(spec="686d3b1",device="CPU",sklearn=sklearn.__version__,params=PARAMS,
               baseline=B1,external=EXT,split=HOST_SPLIT,cut_sha=CUT_SHA,seed=42,bootstrap=1000,
               calibrator=str(calibrator()),columns=HOST["columns"],inputs=OUTPUTS)
    print("CONFIG",cfg,flush=True)
    assert sklearn.__version__=="1.6.1"
    rows,history,splits = [],[],[]
    outside(rows)
    frame,folds,count,x,a = inputs()
    assert hashlib.sha256(folds.astype("u1").tobytes()).hexdigest()==HOST_SPLIT
    src,y,blocked,g = (frame[k].to_numpy() for k in ("source","label","blocked","group"))
    y = y.astype(int)
    for mode in ("ph","vn"):
        eligible = ~blocked & (src==mode)
        scores = np.full(len(y),np.nan)
        d = np.zeros(len(y),bool)
        for i in range(5):
            valid = np.flatnonzero(folds==i)
            cal = np.flatnonzero(eligible&(folds==(i+1)%5))
            train = np.flatnonzero(eligible&(folds!=i)&(folds!=(i+1)%5))
            p,info = fit(x,a,y,train,cal,valid,src,history,dict(mode=mode,fold=i))
            scores[valid],d[valid] = p,p>=info["cut"]
            splits.append(info)
        assert np.isfinite(scores).all()
        for target in ("ph","vn"):
            m = src==target
            record(rows,"host_"+mode,target,y[m],d[m],scores[m],g[m],a[m],True,~blocked[m])
    for name,records in dict(metrics=rows,history=history,splits=splits).items():
        pd.DataFrame(records).to_csv(name+".csv",index=False)
    cfg.update(seconds=time.monotonic()-START)
    Path("hyperparameters.json").write_text(json.dumps(cfg,indent=2,default=str))
    print("DONE",cfg["seconds"],flush=True)


if __name__=="__main__":
    with threadpool_limits(2):
        transfer()
