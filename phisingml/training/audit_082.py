"""Read development groups and template IDs, never targets or predictions."""


def run82():
    start = time.monotonic()
    assert sklearn.__version__==CFG["sklearn"]
    frame = pd.read_parquet(verified("phresh005.parquet",PILOT["phresh005.parquet"]),
                            filters=[("split","=","train")],columns=["group_id","coverage","features"])
    keys = np.load(verified("intl-keys.npz",PILOT["intl-keys.npz"]),allow_pickle=False)
    idx = np.flatnonzero(keys["splits"]=="train")
    orig = keys["groups"][idx]
    assert len(idx)==10889 and np.array_equal(orig.astype(str),frame.group_id.to_numpy().astype(str))
    full = frame.coverage.eq(62).to_numpy()
    dom = combined_groups(orig,full,partitions65(full,np.stack(frame.loc[full,"features"]))["dom"])
    bridge = np.load(verified("groups070.npy",BRIDGE["sha256"]),allow_pickle=False)
    merged = combined_groups(dom,np.ones(len(dom),bool),bridge)
    assert [len(np.unique(x)) for x in (orig,dom,merged)]==[9169,8590,8321]
    ids = [CFG["pilot_split"]+"/"+str(i) for i in idx]
    rows,proofs = [],[]
    for seed in SEEDS[1:]:
        old = {k:ix for k,*ix in splits_for(orig,seed)}
        for tag,g in (("original",orig),("dom",dom),("bridge",merged)):
            seen = np.zeros(len(ids),int)
            for k,*parts in splits_for(g,seed):
                for role,ix in zip(ROLES,parts):
                    if hash70(ix)!=REF82[tag][seed,k,role]:
                        raise LeakageError("historical role hash mismatch")
                records = {r:[(ids[i],str(g[i])) for i in ix] for r,ix in zip(ROLES,parts)}
                seal = check_split(records,revision=LOCK["revision"],grouping=tag,seed=seed,fold=k,expected_ids=ids)
                proofs.append(seal)
                h = parts[-1]
                seen[h] += 1
                hit = np.isin(h,old[k][2])
                linked = np.isin(g[h],g[old[k][2]])
                rows.append(dict(grouping=tag,seed=seed,fold=k,n=len(h),full=int(full[h].sum()),
                                 direct=int(hit.sum()),linked=int(linked.sum()),
                                 direct_html=int((hit&full[h]).sum()),linked_html=int((linked&full[h]).sum()),
                                 same_roles=all(np.array_equal(a,b) for a,b in zip(parts,old[k]))))
            assert (seen==1).all()
            print("CHECKED",seed,tag,flush=True)
    pd.DataFrame(rows).to_csv("overlap.csv",index=False)
    Path("proofs.json").write_text(json.dumps(proofs,indent=2))
    cfg = dict(spec="7d32ac6",revision=LOCK["revision"],split=CFG["pilot_split"],fits=0,
               seconds=time.monotonic()-start,role_hashes=len(proofs)*4)
    Path("config082.json").write_text(json.dumps(cfg,indent=2))
    print("DONE",cfg,flush=True)
