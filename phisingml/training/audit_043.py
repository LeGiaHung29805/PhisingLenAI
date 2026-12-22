"""Fold-local attribution of linear margins. Export only aggregates."""
import numpy as np
import pandas as pd


def parts043(bundle,counts,a,expected,names):
    keep,tf,scaler,linear = bundle[:4]
    text = tf.transform(counts[:,keep])
    coef = linear.coef_[0]
    num = np.clip(scaler.transform(a),-5,5)*.12*coef[-28:]
    out = {name:num[:,j] for j,name in enumerate(names)}
    out["numeric_total"] = num.sum(axis=1)
    if len(bundle)==6:
        text = weighted(text,keep,bundle[5])
        k = int(keep[:2**20].sum())
        out["host_grams"] = text[:,:k]@coef[:k]
        out["path_grams"] = text[:,k:]@coef[k:-28]
    out["grams_total"] = text@coef[:-28]
    rebuilt = out["numeric_total"]+out["grams_total"]+linear.intercept_[0]
    np.testing.assert_allclose(rebuilt,expected,atol=1e-6,rtol=1e-6)
    out["margin"] = expected
    return out


def paired043(df,values):
    strata = ["https","path","host","query","sub"]
    control = df.both_tp
    means = pd.DataFrame(values)[control].groupby([df[k] for k in strata]).mean()
    index = pd.MultiIndex.from_frame(df[strata])
    keep = df.common.to_numpy() & index.isin(means.index)
    matched = means.reindex(index[keep])
    for key,x in values.items():
        yield dict(feature=key,matched=int(keep.sum()),fn_mean=x[keep].mean(),
                   tp_mean=matched[key].mean(),delta=x[keep].mean()-matched[key].mean())


def audit043(store,f,held,models,old,new,a,y,g,z,cuts,pred,names):
    signal = (z>=cuts)@np.array([4,2,1])
    lhs,rhs = pred
    df = pd.DataFrame(dict(fold=f,label=y,group=g,b022=lhs,avg=rhs,signal=signal,
                           common=(y==1)&~lhs&~rhs,both_tp=(y==1)&lhs&rhs,
                           https=a[:,21].astype(int),path=np.digitize(a[:,3],[2,11,31]),
                           host=np.digitize(a[:,1],[13,21]),query=a[:,4]>0,sub=a[:,6]>0))
    df["signature"] = [hashlib.sha256((l+r).encode()).hexdigest()
                       for l,r in zip(fingerprints(old,a),fingerprints(new,a))]
    store["frames"].append(df)
    for j,(name,text) in enumerate(zip(("022","026"),(old,new))):
        values = parts043(models[j],text,a,z[:,j],names)
        values["tree_probability"] = z[:,2]
        store["attribution"].extend(dict(fold=f,model=name,**row) for row in paired043(df,values))
    log("COMMON",f,int(df.common.sum()),"COMPONENT CUTS",cuts.tolist())


def export043(store):
    df = pd.concat(store["frames"],ignore_index=True)
    assert len(df)==89827 and df.common.sum()==2995 and (df.common&(df.signal==0)).sum()==2307
    assert df.groupby("group").fold.nunique().max()==1
    sig = df.groupby("signature")
    df["repeated"] = sig.label.transform("size")>1
    df["mixed"] = sig.label.transform("nunique")>1
    df["crossfold"] = sig.fold.transform("nunique")>1
    for name,cols in [("signals",["fold","label","b022","avg","signal"]),
                      ("strata",["fold","label","https","path","host","query","sub"]),
                      ("signatures",["label","repeated","mixed","crossfold"])]:
        tab = df.groupby(cols).agg(n=("label","size"),groups=("group","nunique"),
                 signatures=("signature","nunique"),common=("common","sum"),both_tp=("both_tp","sum"),
                 positive022=("b022","sum"),positive_avg=("avg","sum"))
        tab.to_csv(name+".csv")
    pd.DataFrame(store["attribution"]).to_csv("attribution.csv",index=False)
    log("AUDIT043",len(df),int(df.common.sum()),df[df.common].group.nunique())
