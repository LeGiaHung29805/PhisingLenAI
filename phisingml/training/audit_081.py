"""No training or threshold selection. Emit only aggregate diagnostics."""
import numpy as np
import pandas as pd

ROLES = ("learn","cal","tune","held")


def compare81(y,d):
    pos = y==1
    return dict(n=len(y),positive=int(pos.sum()),negative=int((~pos).sum()),
                tp=int(d[pos].sum()),fp=int(d[~pos].sum()),
                recall=float(d[pos].mean()) if pos.any() else None,
                fpr=float(d[~pos].mean()) if (~pos).any() else None)


def rank81(records):
    a = pd.DataFrame(records,columns=["arm","seed","fp","tn"])
    assert (a.fp+a.tn==967).all()
    fp = a.pivot(index="arm",columns="seed",values="fp")
    assert fp.shape==(18,5) and fp.notna().all().all()
    rows = []
    for s in fp:
        avg = fp.drop(columns=s).mean(axis=1)
        first = avg.idxmin()
        rows.append(dict(seed=s,diagnostic=first,other4=avg[first]/967,omitted=fp.loc[first,s]/967,
                         root_other4=avg["ROOT"]/967,root_omitted=fp.loc["ROOT",s]/967,
                         rank_corr=avg.rank().corr(fp[s].rank())))
    return rows


def cross81(keys,blocks):
    sets = [set(keys[ix]) for ix in blocks]
    return sum(len(left&right) for i,left in enumerate(sets) for right in sets[:i])


def pool81(bridge,text,a,bundle):
    _,groups,_,_,_,pool,lex,num = scale70(bridge)
    assert len(pool)==77243 and hash70(pool)=="3c6de1624dadf3b8294fe91f9d373d3e42f4b4a16cbba21275aeef06a3c2d954"
    tr = lex[pool]
    n = num[pool]
    keep,tf,scaler,_,_ = bundle
    df = np.asarray((tr>0).sum(axis=0)).ravel()
    assert np.array_equal(df>=2,keep)
    np.testing.assert_allclose(tf.idf_,np.log((1+len(pool))/(1+df[keep]))+1,rtol=1e-6)
    np.testing.assert_allclose(scaler.mean_,n.astype(float).mean(axis=0),atol=1e-10)
    np.testing.assert_allclose(scaler.var_,n.astype(float).var(axis=0),atol=1e-10)
    prior = set(fingerprints(tr,n))
    dup = np.array([v in prior for v in fingerprints(text,a)])
    return dict(pool=len(pool),group_overlap=len(np.intersect1d(groups[pool],bridge)),
                identical_features=int(dup.sum()),idf_columns=int(keep.sum()),scaler_columns=n.shape[1])


def run81():
    start = time.monotonic()
    assert sklearn.__version__==CFG["sklearn"] and catboost.__version__==CFG["catboost"]
    y,orig,full,text,a,x = inputs()
    bridge = np.load(verified("groups070.npy",BRIDGE["sha256"]))
    parts = partitions65(full,x[full])
    g = combined_groups(combined_groups(orig,full,parts["dom"]),np.ones(len(y),bool),bridge)
    assert len(np.unique(g))==8321
    axes = np.load(verified("axes066.npy",AXES["sha256"]))
    name,bundle,models = joblib.load(verified("url_ROOT079.joblib",ROOT_SHA))
    assert name=="ROOT"
    cfg = dict(spec="8d99635",fits=0,root_sha=ROOT_SHA,b3_sha=PINS["folds075.joblib"],
               revision=LOCK["revision"],split=CFG["pilot_split"],reuse=REUSE81,**pool81(bridge,text,a,bundle))
    print("POOL",cfg,flush=True)
    bank = {(s,k):(cuts,tree,platt) for s,k,arm,cuts,_,tree,platt in
            joblib.load(verified("folds075.joblib",cfg["b3_sha"])) if arm=="pilot"}
    url = {(s,k):(lr,cuts) for s,k,lr,cuts in models}
    prior = {(int(r["seed"]),int(r["fold"]),r["route"]):float(r["threshold"]) for r in PRIOR81 if r["part"]=="tune"}
    modes = {"original":None,"https":21,"subdomain":6}
    raw,html = {},{}
    for mode,col in modes.items():
        z,b = a.copy(),x.copy()
        if col is not None:
            z[:,col] = z[:,col]==0
            b[full,col] = b[full,col]==0
        raw[mode] = margins(bundle,text,z)
        html[mode] = b
    masks = dict(all=full,early=full&~axes[:,0],late=full&axes[:,0],en=full&~(axes[:,1]|axes[:,2]),
                 other=full&axes[:,1],unknown=full&axes[:,2])
    for i,key in enumerate(("http_root","http_path","https_root","https_path")):
        masks[key] = full&(cells(a)[0]==i)
    for q in (0,1):
        for u in (0,1):
            masks[f"root_q{q}s{u}"] = masks["https_root"]&((a[:,4]>0)==q)&((a[:,6]>0)==u)
    out = dict(splits=[],bias=[],sensitivity=[],exposure=[],ranking=rank81(ARMS81),historical=PRIOR81)
    for seed in SEEDS[1:]:
        old = {k:blocks for k,*blocks in splits_for(orig,seed)}
        votes = {r:{m:np.zeros(len(y),bool) for m in modes} for r in ("B1","B3","W50")}
        marks = {}
        for k,*blocks in splits_for(g,seed):
            for tag,ixs in (("047",old[k]),("073",blocks)):
                for role,ix in zip(ROLES,ixs):
                    assert hash70(ix)==HASH81[tag,seed,k,role],(tag,seed,k,role)
            h = blocks[-1]
            item = dict(seed=seed,fold=k,n=len(h),full=int(full[h].sum()))
            for key,ids in dict(original=orig,bridge=bridge,merged=g).items():
                item[key] = cross81(ids,blocks)
            for key in ("html","visible","dom"):
                ids = np.full(len(y),-1,dtype=int)
                ids[full] = parts[key]
                item[key] = cross81(ids,[ix[full[ix]] for ix in blocks])
            for role,ix in zip(ROLES,old[k]):
                hit = np.isin(h,ix)
                related = np.isin(g[h],g[ix])
                item["old_"+role] = int(hit.sum())
                item["linked_"+role] = int(related.sum())
                for label,mask in [(role,hit),("linked_"+role,related)]:
                    marks.setdefault(label,np.zeros(len(y),bool))[h] = mask
            item["tune_neg"] = int(((y[h]==0)&np.isin(h,old[k][2])).sum())
            out["splits"].append(item)
            h = h[full[h]]
            lr,cuts = url[seed,k]
            oldcuts,tree,platt = bank[seed,k]
            for mode in modes:
                p = lr.predict_proba(raw[mode][h])[:,1]
                logits = logit(np.clip(tree.predict_proba(html[mode][h])[:,1],1e-7,1-1e-7))
                q = platt.predict_proba(logits[:,None])[:,1]
                for r,v in zip(votes,(p,q,.5*(p+q))):
                    assert cuts[r]==oldcuts[r]==REF[seed,k,r][0]
                    if r!="B3":
                        assert prior[seed,k,r]==cuts[r]
                    votes[r][mode][h] = v>=cuts[r]
        marks["held_only"] = marks["held"]&~(marks["linked_learn"]|marks["linked_cal"]|marks["linked_tune"])
        for r,values in votes.items():
            d = values["original"]
            assert (int(d[y==1].sum()),int(d[y==0].sum()))==EXPECTED[r,seed]
            for key,mask in marks.items():
                m = mask&full
                out["exposure"].append(dict(seed=seed,route=r,subset=key,**compare81(y[m],d[m])))
            for key,m in masks.items():
                base = dict(seed=seed,route=r,subset=key)
                out["bias"].append(dict(**base,groups=len(np.unique(g[m])),**compare81(y[m],d[m])))
                for mode in ("https","subdomain"):
                    alt = values[mode]
                    out["sensitivity"].append(dict(**base,mode=mode,changed=int((d[m]!=alt[m]).sum()),
                        up=int((~d[m]&alt[m]).sum()),down=int((d[m]&~alt[m]).sum()),**compare81(y[m],alt[m])))
        print("CHECKED",seed,flush=True)
    for name,rows in out.items():
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    cfg["seconds"] = time.monotonic()-start
    Path("config081.json").write_text(json.dumps(cfg,indent=2))
    print("DONE",cfg["seconds"],flush=True)
