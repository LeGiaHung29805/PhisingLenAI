"""Source and path diagnostics on existing development data."""
import numpy as np


def stats80(y,g,d):
    _,ix = np.unique(g,return_inverse=True)
    ix = ix.ravel()
    a = np.stack([np.bincount(ix,weights=v) for v in (y,1-y,y*d,(1-y)*d)],axis=1)
    patterns,n = np.unique(a,axis=0,return_counts=True)
    draws = np.random.default_rng(80).multinomial(len(a),n/len(a),size=1000)@patterns
    totals = a.sum(axis=0)
    row = dict(groups=len(a),positive=int(totals[0]),negative=int(totals[1]),tp=totals[2],fp=totals[3])
    for k,key in enumerate(("recall","fpr")):
        if totals[k]:
            row[key] = totals[k+2]/totals[k]
            valid = draws[:,k]>0
            row[key+"_draws"] = int(valid.sum())
            if len(a)>1:
                row[key+"_lo"],row[key+"_hi"] = np.quantile(draws[valid,k+2]/draws[valid,k],[.025,.975])
    return row


def profile80(out,source,route,y,g,a,d,extra=None):
    root = (a[:,3]==1)&(a[:,21]==1)
    query,sub = a[:,4]>0,a[:,6]>0
    masks = dict(all=np.ones(len(y),bool),https_root=root)
    for q in (0,1):
        for s in (0,1):
            masks[f"q{q}s{s}"] = root&(query==q)&(sub==s)
    for key,m in (extra or {}).items():
        masks[key] = m
    for key,m in masks.items():
        if m.any():
            out.append(dict(source=source,route=route,subset=key,**stats80(y[m],g[m],d[m])))
    print("PROFILE",source,route,len(y),flush=True)


def run80():
    start = time.monotonic()
    assert sklearn.__version__==CFG["sklearn"] and catboost.__version__==CFG["catboost"]
    bridge = np.load(verified("groups070.npy",BRIDGE["sha256"]))
    out = []
    international(out,bridge)
    y,g,full,text,a,x = inputs()
    g = combined_groups(g,full,partitions65(full,x[full])["dom"])
    g = combined_groups(g,np.ones(len(y),bool),bridge)
    assert len(np.unique(g))==8321
    axes = np.load(verified("axes066.npy",AXES["sha256"]))
    name,bundle,models = joblib.load(verified("url_ROOT079.joblib",ROOT_SHA))
    assert name=="ROOT" and len(models)==25
    raw = margins(bundle,text,a)
    bank = {(s,k):(cuts,tree,platt) for s,k,arm,cuts,_,tree,platt in
            joblib.load(verified("folds075.joblib",PINS["folds075.joblib"])) if arm=="pilot"}
    url = {(s,k):(lr,cuts) for s,k,lr,cuts in models}
    votes = {r:[] for r in ("B1","B3","W50")}
    for s in SEEDS[1:]:
        pred = {r:np.zeros(len(y),bool) for r in votes}
        for k,_,_,_,h in splits_for(g,s):
            assert hash70(h)==HELD[s,k]
            h = h[full[h]]
            model,cuts = url[s,k]
            old,tree,platt = bank[s,k]
            p = model.predict_proba(raw[h])[:,1]
            logits = logit(np.clip(tree.predict_proba(x[h])[:,1],1e-7,1-1e-7))
            q = platt.predict_proba(logits[:,None])[:,1]
            for r,v in zip(votes,(p,q,.5*(p+q))):
                assert old[r]==cuts[r]==REF[s,k,r][0]
                pred[r][h] = v>=cuts[r]
        for r,d in pred.items():
            assert (int(d[y==1].sum()),int(d[y==0].sum()))==EXPECTED[r,s]
            votes[r].append(d[full])
    a,x = a[full],x[full]
    diff = {str(i):int((a[:,i]!=x[:,i]).sum()) for i in range(28)}
    root = (a[:,21]==1)&(a[:,3]==1)
    missing = x[:,3]==0
    assert np.array_equal(missing,a[:,3]!=x[:,3]) and (a[missing,3]==1).all()
    future,other,unknown = axes[full].T
    extra = dict(early=~future,late=future,en=~other&~unknown,other=other,
                 added_slash=root&missing,existing_slash=root&~missing)
    for r,ds in votes.items():
        profile80(out,"pilot",r,y[full],g[full],a,np.mean(ds,axis=0),extra)
    pd.DataFrame(out).to_csv("profiles.csv",index=False)
    cfg = dict(spec="95ea44e",changed=diff,seed=80,draws=1000,fits=0,root_sha=ROOT_SHA,
               b1_sha=B1["sha256"],b3_sha=PINS["folds075.joblib"],seconds=time.monotonic()-start)
    Path("config080.json").write_text(json.dumps(cfg,indent=2))
    print("DONE",cfg,flush=True)
