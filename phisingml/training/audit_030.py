"""Paired, out-of-fold sensitivity measurements. Aggregate outputs only."""
import numpy as np
import pandas as pd

NAMES = ("url_length host_length domain_length path_length query_length depth subdomain_count "
         "parameters dots host_hyphens at double_slash underscores percent_encoded host_digits "
         "digit_ratio uppercase_ratio url_entropy host_entropy ip punycode https unusual_port "
         "shortener free_host risky_tld sensitive_words brand_distance").split()


def transformed(x,other,variant):
    b = x.copy()
    if variant=="MASK":
        b[:,21] = 0
    elif variant=="NEUTRAL":
        b[x[:,21]==1] = other[x[:,21]==1]
    elif variant!="FULL":
        raise ValueError(variant)
    return b


def protocol_pairs(text,a):
    with np.load(verified("protocol030.npz",PROTOCOL["sha256"])) as data:
        keys = data["keys"]
        assert len(keys)==PROTOCOL["unique"]
        wanted = np.array(list(fingerprints(text,a)),dtype="S64")
        ix = np.searchsorted(keys,wanted)
        assert (ix<len(keys)).all() and np.array_equal(keys[ix],wanted)
        b = a.copy()
        b[:,[0,15,17,21]] = data["alt"][ix]
    assert (b[:,21]==1-a[:,21]).all() and (b[:,0]-a[:,0]==1-2*a[:,21]).all()
    return b


def perturb(models,z,x,b):
    # Text and intercept are unchanged. Only the final 28 numeric coefficients move.
    out = z.copy()
    for j,model in enumerate(models):
        scaler,svm = model[2:4]
        delta = (np.clip(scaler.transform(b),-5,5)*.12).astype(np.float64)
        delta -= np.clip(scaler.transform(x),-5,5)*.12
        out[:,j] += delta @ svm.coef_[0,-28:]
    out[:,2] = models[0][4].predict_proba(b)[:,1]
    return out


def audit_fold(store,variant,f,held,models,frozen,zh,y,raw,alt,old,new):
    original,swap = raw[held],alt[held]
    x = transformed(original,swap,variant)
    https = original[:,21]==1
    root = (original[:,3]==1)&(original[:,5]==1)
    masks = dict(all=np.ones(len(y),bool),https=https,http=~https,root=root,other=~root,
                 medium_other=(original[:,1]>12)&(original[:,1]<=20)&~root,
                 subdomain=original[:,6]>0,no_subdomain=original[:,6]==0,
                 query=original[:,4]>0,no_query=original[:,4]==0)
    def predict(z):
        return np.array([layer.predict_proba(inputs(method,z))[:,1] for method,(layer,_) in frozen.items()])
    cuts = np.array([c["primary"] for _,c in frozen.values()])[:,None]
    base = predict(zh)
    pred = base>=cuts
    if variant=="FULL":
        store["baseline"][f] = pred
    control = store["baseline"][f]
    joint = (y==1)&~control.any(axis=0)
    assert len(y)==control.shape[1]
    for i,method in enumerate(METHODS):
        for group,m in masks.items():
            flags = pred[i,m]
            truth = y[m]
            store["slices"].append(dict(variant=variant,fold=f,model=method,group=group,
                positive=int(truth.sum()),negative=int((truth==0).sum()),joint=int(joint[m].sum()),
                joint_saved=int((joint[m]&flags).sum()),tp=int(sum(flags&(truth==1))),
                fp=int(sum(flags&(truth==0))),**changes(truth,(control[i,m],flags))))
    other = transformed(swap,original,variant)
    if variant=="NEUTRAL":
        assert np.array_equal(other,x)
    flag = x.copy()
    if variant=="FULL":
        flag[:,21] = 1-flag[:,21]
    for intervention,b in (("scheme",other),("flag",flag)):
        z = triple(models,(old[held],new[held]),b)
        np.testing.assert_allclose(z,perturb(models,zh,x,b),atol=1e-8,rtol=0)
        prob = predict(z)
        after = prob>=cuts
        if variant=="NEUTRAL" or (variant=="MASK" and intervention=="flag"):
            assert np.array_equal(pred,after)
        for i,method in enumerate(METHODS):
            for group in ("http","https"):
                m = masks[group]
                store["pairs"].append(dict(variant=variant,fold=f,model=method,group=group,
                    intervention=intervention,joint_flips=int((joint&m&~pred[i]&after[i]).sum()),
                    **changes(y[m],(pred[i,m],after[i,m]))))
    if variant!="FULL":
        return
    rng = np.random.default_rng(42+f)
    order = np.arange(len(y))
    for m in (https,~https):
        order[m] = rng.permutation(order[m])
    global_order = rng.permutation(len(y))
    def losses(p):
        p = np.clip(p,1e-12,1-1e-12)
        return -np.where(y==1,np.log(p),np.log1p(-p))
    for col,name in enumerate(NAMES):
        b = x.copy()
        b[:,col] = x[global_order if col==21 else order,col]
        prob = predict(perturb(models,zh,x,b))
        loss = losses(prob)-losses(base)
        for i,method in enumerate(METHODS):
            for group in ("all","http","https"):
                m = masks[group]
                store["sensitivity"].append(dict(fold=f,model=method,group=group,feature=name,
                    n=int(m.sum()),loss_sum=float(loss[i,m].sum()),
                    **changes(y[m],(pred[i,m],prob[i,m]>=cuts[i,0]))))
    log("SENSITIVITY",f,len(NAMES))


def study(old,new,raw,y,g,template,config):
    from io import StringIO
    alt = protocol_pairs(old,raw)
    store = dict(baseline={},pairs=[],sensitivity=[],slices=[])
    config.update(protocol=PROTOCOL,ci={})
    for variant in ("FULL","MASK","NEUTRAL"):
        log("VARIANT",variant)
        a = transformed(raw,alt,variant)
        config["ci"][variant] = evaluate(old,new,a,y,g,template,variant,store,raw,alt)
        for key in ("splits","metrics","changes"):
            expected = pd.read_csv(StringIO(REFERENCE[key]),dtype={"model":str})
            actual = pd.read_csv(variant+"_"+key+".csv",dtype={"model":str})
            if variant=="FULL" or key=="splits":
                pd.testing.assert_frame_equal(actual,expected,rtol=0,atol=1e-10)
        log("VERIFIED",variant)
    for key in ("pairs","sensitivity","slices"):
        pd.DataFrame(store[key]).to_csv(key+".csv",index=False)
    assert sum(r["joint"] for r in store["slices"] if r["group"]=="all" and
               r["model"]=="AVG" and r["variant"]=="FULL")==2995
