"""Paired path feature ablations on frozen group splits."""
import numpy as np
import pandas as pd

DROP = {"FULL":(), "NO_LEN":(3,), "NO_DEPTH":(5,), "NEITHER":(3,5)}


def ablate(raw,variant):
    a = raw.copy()
    for j in DROP[variant]:
        a[:,j] = 0
    return a


def proxies(raw,new):
    length = raw[:,3].astype(int)
    numeric = raw[:,0]-(7+raw[:,21])-raw[:,1]-raw[:,4]-(raw[:,4]>0)
    mass = np.asarray(new[:,2**20:].sum(axis=1)).ravel()
    expected = sum(np.maximum(0,length-i) for i in range(1,5))
    return dict(n=len(raw),length_from_url=int(sum(numeric==length)),
                length_from_path_counts=int(sum(mass==expected)),
                depth_one=int(sum(raw[:,5]==1)),root=int(sum(length==1)))


def groups_for(raw):
    length = raw[:,3]
    masks = dict(all=np.ones(len(raw),bool),root=length==1,other=length>1,
                 short=(length>=2)&(length<=10),medium=(length>10)&(length<=30),long=length>30,
                 query=raw[:,4]>0,no_query=raw[:,4]==0,subdomain=raw[:,6]>0,no_subdomain=raw[:,6]==0)
    for name,m in list(masks.items()):
        for flag,scheme in enumerate(("http","https")):
            masks[scheme+"_"+name] = m&(raw[:,21]==flag)
    return masks


def audit_fold(store,variant,f,held,raw,y,w,pred):
    checksum = hashlib.sha256(w.tobytes()).hexdigest()
    assert checksum==store["weights"].setdefault(f,checksum)
    if variant=="FULL":
        store["control"][f] = pred.copy()
    for i,method in enumerate(METHODS):
        for name,m in groups_for(raw[held]).items():
            p = pred[i,m]
            truth = y[held][m]
            store["rows"].append(dict(variant=variant,fold=f,model=method,group=name,
                positive=int(truth.sum()),negative=int((truth==0).sum()),
                tp=int(sum(p&(truth==1))),fp=int(sum(p&(truth==0))),
                **changes(truth,(store["control"][f][i,m],p))))


def study(old,new,raw,y,g,template,config):
    from io import StringIO
    store = dict(control={},weights={},rows=[])
    config.update(variants=DROP,ci={},weights=store["weights"],proxies=proxies(raw,new))
    log("PROXIES",config["proxies"])
    for variant in DROP:
        log("VARIANT",variant)
        a = ablate(raw,variant)
        config["ci"][variant] = evaluate(old,new,a,y,g,template,variant,store,raw)
        for key in ("splits","metrics","changes"):
            expected = pd.read_csv(StringIO(REFERENCE[key]),dtype={"model":str})
            actual = pd.read_csv(variant+"_"+key+".csv",dtype={"model":str})
            if variant=="FULL" or key=="splits":
                pd.testing.assert_frame_equal(actual,expected,rtol=0,atol=1e-10)
        log("VERIFIED",variant)
    pd.DataFrame(store["rows"]).to_csv("slices.csv",index=False)
