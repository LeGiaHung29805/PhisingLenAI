"""Fixed-score diagnostics. No training or threshold search."""
import numpy as np
import pandas as pd


def cells(a):
    core = 2*(a[:,21]==1)+(a[:,3]>1)
    return core,4*core+2*(a[:,4]>0)+(a[:,6]>0)


def decompose(left,right,minimum=20):
    # Negative counts, false positives per stratum. Normalize within shared support.
    valid = (left[:,0]>=minimum)&(right[:,0]>=minimum)
    result = dict(shared=int(valid.sum()))
    parts = []
    for tag,x in zip(("left","right"),(left,right)):
        n,fp = x[valid].T
        result[tag+"_coverage"] = n.sum()/x[:,0].sum()
        if valid.any():
            parts.append((n/n.sum(),fp/n))
    if parts:
        (p,a),(q,b) = parts
        result.update(delta=q@b-p@a,mix=(q-p)@((a+b)/2),within=(q+p)@((b-a)/2))
        assert abs(result["delta"]-result["mix"]-result["within"])<1e-12
    return result


def measure(y,g,gap):
    d = gap>=0
    pos = y==1
    neg = ~pos
    tp,fp = int(d[pos].sum()),int(d[neg].sum())
    return dict(n=len(y),tp=tp,fp=fp,tn=int(neg.sum()-fp),fn=int(pos.sum()-tp),
                recall=tp/pos.sum() if pos.any() else None,fpr=fp/neg.sum() if neg.any() else None,
                group_fpr=pd.Series(d[neg]).groupby(g[neg]).mean().mean(),
                far=int((neg&(gap>.10)).sum()))


def profile(out,route,source,y,g,a,gap):
    keys = dict(route=route,source=source)
    out["metrics"].append(dict(**keys,**measure(y,g,gap)))
    tables = []
    for bins,ids in zip((4,16),cells(a)):
        tab = np.zeros((bins,2))
        for code in range(bins):
            m = ids==code
            if m.any():
                r = measure(y[m],g[m],gap[m])
                out["cells"].append(dict(**keys,bins=bins,cell=code,**r))
                tab[code] = r["fp"]+r["tn"],r["fp"]
        tables.append(tab)
    return tables


def contrast(out,route,axis,pair):
    for n,x,y in zip((4,16),*pair):
        out["effects"].append(dict(route=route,axis=axis,bins=n,**decompose(x,y)))


def international(out,bridge):
    bundle = joblib.load(verified(B1["artifact"],B1["sha256"]))
    cut = B1["threshold"]
    assert bundle["thresholds"]["b1"]==cut and bundle["policy_sha"]==B1["policy_sha"]
    labels,groups,_,_,va,_,lex,num = scale70(bridge)
    y,g,a,text = labels[va],groups[va],num[va],lex[va]
    del lex,num
    pair = []
    for tag in ("validation","uci"):
        if tag=="uci":
            ROOT["hashes"].update(PATCH)
            data = np.load(verified("uci017-keys.npz",EXT["uci017-keys.npz"]))
            assert set(data["splits"])=={"external"}
            y,g = data["labels"],data["groups"]
            text = load_npz(verified("uci017.npz",EXT["uci017.npz"]))
            a = np.load(verified("uci017.npy",EXT["uci017.npy"]))
            text,a = apply_patch(text,a,patches(["outside020","reverse020"]),np.ones(len(y),bool))
        y = y.astype(int)
        assert np.isin(a[:,21],[0,1]).all()
        def score(x):
            return bundle["logistic"].predict_proba(margins(bundle["b1"],text,x))[:,1]-cut
        gap = score(a)
        pair.append(profile(out,"B1_022",tag,y,g,a,gap))
        r = out["metrics"][-1]
        print(tag,r,flush=True)
        assert (r["n"],r["tp"],r["fp"])==dict(validation=(4000,802,60),uci=(179171,48145,2152))[tag]
        altered = a.copy()
        altered[:,21] = 1-a[:,21]
        flipped = score(altered)
        for i in range(4):
            m = cells(a)[0]==i
            if m.any():
                for mode,z in [("original",gap),("flip",flipped)]:
                    out["sensitivity"].append(dict(source=tag,cell=i,mode=mode,**measure(y[m],g[m],z[m])))
    contrast(out,"B1_022","validation_to_uci",pair)


def pilot(out,bridge):
    y,g,full,text,a,x = inputs()
    g = combined_groups(g,full,partitions65(full,x[full])["dom"])
    g = combined_groups(g,np.ones(len(g),bool),bridge)
    assert len(np.unique(g))==8321
    z = np.load(verified("context073.npy",DATA73["sha256"]))
    future,other,unknown = np.load(verified("axes066.npy",AXES["sha256"])).T
    assert DATA73["signature"]==AXES["signature"]==BRIDGE["signature"]
    raw = margins(joblib.load(verified("base075.joblib",PINS["base075.joblib"])),text,a)
    bank = {(s,k,arm):v for s,k,arm,*v in joblib.load(verified("folds075.joblib",PINS["folds075.joblib"]))}
    assert len(bank)==50
    gaps = {r:[] for r in ("B1","B3","W50","W073")}
    for seed in SEEDS[1:]:
        values = {r:np.full(len(y),np.nan) for r in gaps}
        for k,_,_,_,ix in splits_for(g,seed):
            assert hash70(ix)==HELD[seed,k]
            h = ix[full[ix]]
            for arm,name in [("pilot","W50"),("combined","W073")]:
                cuts,lr,tree,platt = bank[seed,k,arm]
                p = lr.predict_proba(raw[ix])[:,1]
                matrix = x[h] if arm=="pilot" else np.column_stack((x[h],z[h]))
                logits = logit(np.clip(tree.predict_proba(matrix)[:,1],1e-7,1-1e-7))
                q = platt.predict_proba(logits[:,None])[:,1]
                values["B1"][ix] = p-cuts["B1"]
                if arm=="pilot":
                    values["B3"][h] = q-cuts["B3"]
                values[name][ix] = values["B1"][ix]
                values[name][h] = .5*(p[full[ix]]+q)-cuts["W50"]
            for route,v in values.items():
                use = h if route=="B3" else ix
                cut,tp,fp = REF[seed,k,route]
                assert cut==cuts["W50" if route=="W073" else route]
                r = measure(y[use],g[use],v[use])
                assert np.isfinite(v[use]).all() and (r["tp"],r["fp"])==(tp,fp)
                out["replay"].append(dict(seed=seed,fold=k,route=route,threshold=cut,**r))
        for route,v in values.items():
            gaps[route].append(v)
            def summarize(tag,m):
                b = full&m
                return profile(out,route,(seed,tag),y[b],g[b],a[b],v[b])
            summarize("all",full)
            for axis,pair in [("time",[("early",~future),("late",future)]),
                              ("lang",[("en",~other&~unknown),("other",other)])]:
                contrast(out,route,(seed,axis),[summarize(*item) for item in pair])
        b,c,w,t = [values[r]>=0 for r in gaps]
        for label in (0,1):
            m = full&(y==label)
            out["paired"].append(dict(seed=seed,label=label,both=sum(m&w&b&c),b1_only=sum(m&w&b&~c),
                                      b3_only=sum(m&w&~b&c),neither=sum(m&w&~b&~c),
                                      added073=sum(m&t&~w),removed073=sum(m&w&~t)))
        print("REPLAY",seed,"OK",flush=True)
    for route,rows in gaps.items():
        votes = (np.array(rows)>=0).sum(axis=0)
        for count in range(6):
            m = full&(y==0)&(votes==count)
            out["repeat"].append(dict(route=route,votes=count,neg=int(m.sum()),groups=len(np.unique(g[m]))))


def run76():
    start = time.monotonic()
    assert sklearn.__version__==CFG["sklearn"] and catboost.__version__==CFG["catboost"]
    cfg = dict(spec="9fee6c6",device="CPU",fits=0,epochs=0,sklearn=sklearn.__version__,catboost=catboost.__version__,
               baseline=B1,pins=PINS,held_count=len(HELD),seeds=SEEDS[1:],minimum=20,margin=.10)
    print("CONFIG",json.dumps(cfg),flush=True)
    bridge = np.load(verified("groups070.npy",BRIDGE["sha256"]))
    out = {k:[] for k in ("metrics","cells","effects","paired","repeat","replay","sensitivity")}
    international(out,bridge)
    pilot(out,bridge)
    for name,rows in out.items():
        for row in rows:
            for key in ("source","axis"):
                if key in row:
                    value = row[key]
                    row["seed"],row[key] = value if isinstance(value,tuple) else (0,value)
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    cfg["seconds"] = time.monotonic()-start
    Path("config076.json").write_text(json.dumps(cfg,indent=2))
    print("DONE",cfg["seconds"],flush=True)
