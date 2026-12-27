"""Prospective paired ablations on ROOT groups. Only train snapshots are eligible."""
import numpy as np


def measures88(full, base, orig):
    path = verified("phresh005.parquet", PILOT["phresh005.parquet"])
    frame = pd.read_parquet(path, filters=[("split","=","train")], columns=["features","coverage","group_id"])
    assert np.array_equal(frame.group_id.to_numpy().astype(str),np.asarray(orig).astype(str))
    assert np.array_equal(frame.coverage.to_numpy()==62,full)
    # Inputs83 stores features as float32. Compare exactly in the model representation.
    assert np.array_equal(np.stack(frame.features[full]).astype(np.float32),base[full])
    assert signature(frame) == FIELDS["signature"]
    d = np.load(verified("dom059.npz", DOM["sha256"]), allow_pickle=False)["values"]
    f = np.load(verified("fields087.npy", FIELDS["sha256"]), allow_pickle=False)
    c = np.load(verified("context073.npy", CTX["sha256"]), allow_pickle=False)
    b = np.load(verified("brands068.npy", BRANDS["sha256"]), allow_pickle=False)
    ax = np.load(verified("axes066.npy", AXES["sha256"]), allow_pickle=False)
    assert bind87(frame.group_id, frame.coverage, frame.features, f) == FIELDS["join"]
    assert f.shape == (10889,67) and d.shape == c.shape == (10889,21)
    assert np.isnan(d[~full]).all() and np.isnan(c[~full]).all() and (b[~full]==-1).all()
    assert (c[full]>0).sum(0).tolist() == CTX["counts"] and b[full].sum(0).tolist() == BRANDS["counts"]
    assert ax.shape == (len(full),3) and ax.dtype == bool and ax.sum(0).tolist() == AXES["counts"]
    features = {"F"+str(key):v for key,v in zip(FIELDS["ids"],f.T,strict=True)}
    features.update(dict(zip(DOM["names"], d.T, strict=True)))
    features.update(dict(zip(BRANDS["names"], b.T, strict=True)))
    C = dict(zip(sum(CTX["blocks"].values(),[]), c.T, strict=True))
    late,other,unknown = ax.T
    state = np.any(d[:,12:16] > 0,axis=1)
    masks = dict(login=full & (C["login"]>0), payment=full & (C["payment"]>0),
                 explicit_local=full & (d[:,11]>0) & ~state,
                 early=full & ~late, late=full & late, en=full & ~(other|unknown),
                 other=full & other, unknown=full & unknown)
    for tag in ["sensitive_orphan","sensitive_action_absent","sensitive_action_empty",
                "sensitive_action_unknown","sensitive_action_external","F70","F57","F58","F59","F61",
                "heading","repeated","F5","F62","F63","F64","F65","F66","F68"]:
        masks[tag] = full & (features[tag] > 0)
    return features, masks


def changes88(y, g, left, right, mask):
    row = dict(n=int(mask.sum()),groups=len(np.unique(g[mask])))
    for label,change in (("rescued", (y==1) & right & ~left),("lost",(y==1) & left & ~right),
                         ("added_fp",(y==0) & right & ~left), ("fixed_fp",(y==0) & left & ~right)):
        ids,cnt = np.unique(g[change & mask],return_counts=True)
        row[label] = int(cnt.sum())
        row[label+"_groups"] = len(ids)
        row[label+"_max"] = int(cnt.max(initial=0))
    return row


def boot88(y, g, changes, keep, repeats=2000):
    """Paired cluster bootstrap. One mean difference per page across seeds."""
    _,index = np.unique(g[keep],return_inverse=True)
    n = len(np.unique(index))
    pos = y[keep].astype(float)
    delta = np.mean(np.stack(changes),axis=0)[keep]
    blocks = np.column_stack([np.bincount(index,weights=v) for v in (pos,1-pos,pos*delta,(1-pos)*delta)])
    rng = np.random.default_rng(8747)
    ratios = []
    for i in range(0,repeats,40):
        ix = rng.integers(n,size=(min(40,repeats-i),n))
        z = blocks[ix].sum(axis=1)
        assert np.all(z[:,:2]>0)
        ratios.append(z[:,2:]/z[:,:2])
    lo, hi = np.quantile(np.vstack(ratios),[.025,.975],axis=0)
    return dict(bootstrap=repeats,groups=n,recall_low=lo[0],recall_high=hi[0],fpr_low=lo[1],fpr_high=hi[1])


def run_arms88(cfg, start, y, orig, full, text, a, x, ids, g, splits, root, root_path, out, prepared):
    import os
    features, slices = prepared
    core = cells(a)[0]
    masks = {"all": np.ones(len(y), bool), "html": full, "missing": ~full}
    for i, name in enumerate(("http_root","http_path","https_root","https_path")):
        masks[name] = (core == i) & full
    masks.update(slices)
    counts = np.bincount(g)
    largest = g == counts.argmax()
    masks["without_largest"] = ~largest
    cfg.update(run=RUN, recipe=ARMS, budget_per_mille=15, field_join=FIELDS["join"],
               hashes={k:v["sha256"] for k,v in (("059",DOM),("068",BRANDS),("073",CTX),
                                                   ("066",AXES),("087",FIELDS))},
               bootstrap=2000,bootstrap_seed=8747, spec=SPEC, split_proofs=25)
    print("REGISTER", json.dumps(cfg),flush=True)
    base = {}
    report = {"changes":[],"bootstrap":[],"coverage":[]}
    root_path = root_path.resolve()
    pd.DataFrame(out["splits"]).to_csv("splits.csv",index=False)
    for arm, keys in ARMS.items():
        mat = np.column_stack([x]+[features[key] for key in keys]).astype(np.float32)
        assert np.isfinite(mat[full]).all() and mat.shape == (len(y),62+len(keys))
        for key in keys:
            active = full & (features[key]>0)
            _,cnt = np.unique(g[active],return_counts=True)
            report["coverage"].append(dict(arm=arm,field=key,active=int(active.sum()),
                 groups=len(cnt),max_group=int(cnt.max(initial=0))))
            for blocks in splits.values():
                tr = blocks[0]
                _require(len(np.unique(features[key][tr[full[tr]]]))>1,"no variation on learn "+key)
        print("ARM",arm,keys,mat.shape,flush=True)
        Path(arm).mkdir()
        os.chdir(arm)
        result = {key:[] for key in ("history","loss","folds","metrics")}
        changes = {key:[] for key in ("W50","B3")}
        seals = {}
        for seed in SEEDS[1:]:
            seen = np.zeros(len(y),int)
            scores = {r:np.full(len(y),np.nan) for r in ROUTES83}
            pred = {r:np.zeros(len(y),bool) for r in ROUTES83}
            for k in range(1,6):
                blocks = splits[seed,k]
                held = blocks[-1]
                assert not seen[held].any() and digest(root_path)==cfg["root_sha"]
                probs,decisions = fold83(seed,k,blocks,ids,g,y,full,text,a,mat,root,root_path,result,seals)
                for key in ROUTES83:
                    scores[key][held] = probs[key]
                    pred[key][held] = decisions[key]
                seen[held] += 1
                for name in ("B3","cal1","cal3"):
                    Path(f"{seed}-{k}-{name}.joblib").unlink()
            assert (seen==1).all() and np.array_equal(pred["B1"][~full],pred["W50"][~full])
            if arm == "base":
                base[seed] = pred
            assert np.array_equal(pred["B1"],base[seed]["B1"])
            for key in ROUTES83:
                if key != "B1":
                    changes[key].append(pred[key].astype(int)-base[seed][key].astype(int))
                for tag,m in masks.items():
                    if key=="B1" and tag!="all":
                        continue
                    use = m & full if key=="B3" else m
                    if not use.any() or (key=="B3" and tag=="all"):
                        continue
                    row = stats83(y[use], scores[key][use], pred[key][use])
                    result["metrics"].append(dict(seed=seed,route=key,subset=tag,**row))
                    if tag==("html" if key=="B3" else "all"):
                        if arm=="base" or key=="B1":
                            assert [row[j] for j in ("tp","fp","tn","fn")] == PRIOR_COUNTS[seed,key]
                        print("HELD", arm,seed,key,tag,row,flush=True)
                    if key != "B1":
                        report["changes"].append(dict(arm=arm,seed=seed,route=key,subset=tag,
                            **changes88(y,g,base[seed][key],pred[key],use)))
        _require(len(seals)==75 and len(result["folds"])==150, "missing pin")
        for key in changes:
            use = full if key=="B3" else masks["all"]
            report["bootstrap"].append(dict(arm=arm,route=key,**boot88(y,g,changes[key],use)))
        for name,rows in result.items():
            pd.DataFrame(rows).to_csv(name+".csv",index=False)
        os.chdir("..")
    root_path.unlink()
    for name,rows in report.items():
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    cfg.update(seconds=time.monotonic()-start, pins=75*len(ARMS), fittings=25*len(ARMS))
    Path("config.json").write_text(json.dumps(cfg,indent=2))
    print("DONE",RUN,cfg["seconds"],cfg["pins"],flush=True)
