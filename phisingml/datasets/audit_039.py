from scipy.sparse import save_npz


def quarantine(frame):
    # Block entire groups. A mixed host may reflect different paths.
    same = frame.groupby("key")
    mixed = same.label.transform("nunique")>1
    multi = same.group.transform("nunique")>1
    frame["mixed"] = mixed
    frame["multi"] = multi
    frame["blocked"] = (mixed | multi | frame.hit).groupby(frame.group).transform("any")
    return frame


def vietnam(cols):
    df = pd.read_parquet(verified("vn005.parquet",PILOT["vn005.parquet"]))
    ix = np.flatnonzero(df.split.eq("train"))
    v = df.iloc[ix]
    assert len(ix)==7452 and v.label.sum()==1228 and v.group_id.nunique()==4918
    va = np.stack(v.features.to_list()).astype(np.float32)
    vx = load_npz(verified("vn.npz",PILOT["vn.npz"]))[ix]
    link = np.load(verified("link039.npz",HOST["files"]["link039.npz"]))
    keys = np.array(list(fingerprints(vx,va)),dtype="S64")
    print("VN aligned",int(sum(keys==link["keys"])),flush=True)
    assert np.array_equal(keys,link["keys"])
    num = va[:,[i if i<21 else i-1 for i in cols]]
    assert np.array_equal(num,link["features"])
    assert len(set(zip(v.group_id,link["domain"])))==len(np.unique(link["domain"]))==4918
    x = load_npz(verified("vn039.npz",HOST["files"]["vn039.npz"]))
    return (x,num,v.label.to_numpy(),v.group_id.to_numpy(),ix),link


def run():
    cols = HOST["columns"]
    vn,link = vietnam(cols)
    y,g,split,n,lex,a = load_inputs()
    assert n==89827 and len(np.unique(g[:n]))==72208
    lex,a = apply_patch(lex[:n],a[:n],patches(["dev020"]),np.ones(n,bool))
    ph = remap(mapping(),lex,a)[:,:2**20].tocsr()
    sources = dict(ph= (ph,a[:,cols].astype(np.float32),y[:n],g[:n],np.arange(n)),vn=vn)
    ref = link["reference"]
    hit = ref>=0
    report = dict(manifest=HOST,overlap_rows=int(hit.sum()),
                  overlap_domains=len(np.unique(link["domain"][hit])),
                  linked_train_rows=int(np.isin(ref,g[:n]).sum()),
                  vn_hosts=len(np.unique(link["hostname"])),outputs={})
    frames = []
    for name,(x,num,labels,groups,ix) in sources.items():
        assert x.shape==(len(ix),2**20) and num.shape==(len(ix),9)
        assert np.isfinite(num).all() and np.isfinite(x.data).all() and (x.data>0).all()
        assert (x.getnnz(axis=1)>0).all() and set(labels)=={0,1}
        keys = list(fingerprints(x.astype(np.float32),num))
        if name=="vn":
            report["vn_host_key_pairs"] = len(set(zip(link["hostname"],keys)))
        frames.append(pd.DataFrame(dict(source=name,label=labels,key=keys,
                      group=[name+"_"+str(i) for i in groups],hit=hit if name=="vn" else False)))
    frame = quarantine(pd.concat(frames,ignore_index=True))
    report["shared_signatures"] = len(set(frames[0].key)&set(frames[1].key))
    assert frame[~frame.blocked].groupby("key").group.nunique().max()==1
    summaries,profiles = [],[]
    for name,(x,num,labels,groups,ix) in sources.items():
        data = frame[frame.source==name]
        keep = ~data.blocked.to_numpy()
        for part,mask in [("train",np.ones(len(ix),bool)),("candidate",keep)]:
            rows = data[mask]
            summaries.append(dict(source=name,part=part,rows=len(rows),positive=int(rows.label.sum()),
                groups=rows.group.nunique(),signatures=rows.key.nunique(),mixed_rows=int(rows.mixed.sum()),
                mixed_keys=rows[rows.mixed].key.nunique(),multi_rows=int(rows.multi.sum()),
                blocked=int(rows.blocked.sum()),nnz=x[mask].nnz))
            for j,col in enumerate(cols):
                z = num[mask,j]
                profiles.append(dict(source=name,part=part,index=col,feature=NAMES[col],
                    unique=len(np.unique(z)),nonzero=np.count_nonzero(z),finite=np.isfinite(z).sum()))
        assert set(labels[keep])=={0,1}
        mat,idx = Path(name+"-host.npz"),Path(name+"-rows.npz")
        save_npz(mat,x[keep])
        np.savez_compressed(idx,numeric=num[keep],row=ix[keep],group=data.group.to_numpy(dtype=str)[keep])
        assert (load_npz(mat)!=x[keep]).nnz==0
        with np.load(idx) as check:
            assert np.array_equal(check["row"],ix[keep]) and np.array_equal(check["numeric"],num[keep])
        for path in (mat,idx):
            report["outputs"][path.name] = digest(path)
    pd.DataFrame(summaries).to_csv("summary.csv",index=False)
    pd.DataFrame(profiles).to_csv("features.csv",index=False)
    Path("overlap.json").write_text(json.dumps(report,indent=2))
    print("DONE",summaries,flush=True)


if __name__=="__main__":
    run()
