    z,raw = margins(cal),margins(valid)
    info = dict(**weight_info,train=len(train),cal=len(cal),valid=len(valid),columns=len(cols),
                svm_iter=int(svm.n_iter_),trees=len(forest.estimators_),base_seconds=time.monotonic()-tic)
    return z,raw,info


def calibrate(mode,z,raw,labels,source):
    tic = time.monotonic()
    params,weights = source_weights(source,mode)
    kwargs = {"logisticregression__sample_weight":params["sample_weight"]} if params else {}
    model = calibrator().fit(z,labels,**kwargs)
    it = int(model[-1].n_iter_.max())
    assert it<model[-1].max_iter
    pc = model.predict_proba(z)[:,1]
    limits = {s:threshold(pc[(source==s)&(labels==0)]) for s in ("ph","vn")}
    cut = max(limits.values())
    info = {"cal_"+k:v for k,v in weights.items()}
    for s in limits:
        neg = pc[(source==s)&(labels==0)]
        fp = int((neg>=cut).sum())
        assert 50*fp<len(neg)
        info.update({s+"_limit":limits[s],s+"_cal_fp":fp,s+"_cal_neg":len(neg)})
    p = model.predict_proba(raw)[:,1]
    info.update(cut=cut,lr_iter=it,cal_seconds=time.monotonic()-tic,
                cal_sha=hashlib.sha256(z.tobytes()).hexdigest(),
                valid_sha=hashlib.sha256(raw.tobytes()).hexdigest())
    return p,info


# FOLD LOOP
    arms = ("natural","balanced")
    predictions = {m:(np.full(len(y),np.nan),np.zeros(len(y),bool)) for m in arms}
    eligible = ~blocked
    for i in range(5):
        valid = np.flatnonzero(folds==i)
        cal = np.flatnonzero(eligible&(folds==(i+1)%5))
        train = np.flatnonzero(eligible&(folds!=i)&(folds!=(i+1)%5))
        z,raw,base_info = fit(x,a,y,train,cal,valid,src,history,dict(mode="balanced",fold=i))
        z.flags.writeable = raw.flags.writeable = False
        for mode in arms:
            scores,decisions = predictions[mode]
            tag = dict(mode=mode,fold=i)
            assert np.isnan(scores[valid]).all()
            p,info = calibrate(mode,z,raw,y[cal],src[cal])
            splits.append(dict(**tag,**base_info,**info))
            print("CAL",tag,info,flush=True)
            profiles.extend(describe(tag,src[valid],y[valid],raw,p))
            scores[valid],decisions[valid] = p,p>=info["cut"]
            for s in ("ph","vn"):
                ix = valid[src[valid]==s]
                row = dict(**tag,source=s,view="all",threshold=info["cut"],
                           **metrics(y[ix],decisions[ix],scores[ix],np.ones(len(ix))))
                rows.append(row)
                print("OOF",row,flush=True)
        assert all(splits[-1][k]==splits[-2][k] for k in ("cal_sha","valid_sha"))
    for mode in arms:
        scores,decisions = predictions[mode]
