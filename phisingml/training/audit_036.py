"""Descriptive source diagnostics only. Cohort is never a B1 feature."""
import numpy as np
import pandas as pd

PROBE = dict(n_estimators=100,min_samples_leaf=5,class_weight="balanced",random_state=42,n_jobs=2)


def cohort036():
    with np.load(checked("split011.npz")) as data:
        cohort = (data["pilot"][data["splits"]=="train"]>=0).astype(int)
        log("SPLIT_FIELDS",data.files)
        return cohort


def probe036(store,f,fit,held,a,y):
    c = store["cohort"]
    for label in (0,1):
        tr = fit[y[fit]==label]
        te = held[y[held]==label]
        model = ExtraTreesClassifier(**PROBE).fit(a[tr],c[tr])
        p = model.predict_proba(a[te])[:,1]
        store["probe"][te] = p
        row = dict(fold=f,label=label,fit=len(tr),fit_pilot=int(c[tr].sum()),
                   held=len(te),held_pilot=int(c[te].sum()),auc=roc_auc_score(c[te],p))
        store["folds"].append(row)
        log("PROBE",row)


def collisions036(text,a,y,g,c):
    rows = []
    for name,keys in (("group",g),("numeric",[r.tobytes() for r in a]),
                      ("lexical",list(fingerprints(text,np.empty((len(y),0))))),
                      ("full",list(fingerprints(text,a)))):
        frame = pd.DataFrame(dict(key=list(keys),label=y,group=g,cohort=c))
        by = frame.groupby("key",sort=False)
        n = by.size()
        row = dict(view=name,unique_keys=len(n),repeated_keys=int((n>1).sum()),extra_rows=int((n-1).sum()))
        for col in ("label","group","cohort"):
            mixed = by[col].nunique()>1
            row[col+"_keys"] = int(mixed.sum())
            row[col+"_rows"] = int(n[mixed].sum())
        rows.append(row)
    pd.DataFrame(rows).to_csv("collisions.csv",index=False)


def report036(store,a,y,g,text):
    c = store["cohort"]
    assert np.isfinite(store["probe"]).all()
    assert SOURCE["revision"]==LOCK["revision"]
    with np.load(verified("source024.npz",SOURCE["sha256"])) as src:
        log("SOURCE_FIELDS",src.files)
        assert len(src["keys"])==SOURCE["rows"]
        status = label_audit(text,a,y,g,c==1,src)
        status[0]["subset"] = "pilot"
        status.append(label_audit(text,a,y,g,c==0,src)[0])
        status[-1]["subset"] = "fresh"
        pd.DataFrame(status).to_csv("labels.csv",index=False)
    collisions036(text,a,y,g,c)
    pred = store["full"][METHODS.index("AVG")].astype(bool)
    slices = groups_for(a)
    slices.update(risky=a[:,25]==1,ordinary=a[:,25]==0)
    rows,stats,aucs = [],[],[]
    for cohort,mask in (("all",c>=0),("pilot",c==1),("fresh",c==0)):
        for part,m in slices.items():
            ix = mask&m
            rows.append(dict(cohort=cohort,part=part,n=int(ix.sum()),groups=len(np.unique(g[ix])),
                             tp=int(sum(ix&pred&(y==1))),fp=int(sum(ix&pred&(y==0))),
                             tn=int(sum(ix&~pred&(y==0))),fn=int(sum(ix&~pred&(y==1)))))
        for j,name in enumerate(NAMES):
            auc = roc_auc_score(y[mask],a[mask,j])
            for label in (0,1):
                v = a[mask&(y==label),j]
                stats.append(dict(cohort=cohort,feature=name,label=label,n=len(v),
                                  nonzero=int((v!=0).sum()),mean=v.mean(),median=np.median(v),label_auc=auc))
    for label in (0,1):
        m = y==label
        for name,x in [("probe_oof",store["probe"])]+list(zip(NAMES,a.T)):
            aucs.append(dict(label=label,feature=name,pilot_auc=roc_auc_score(c[m],x[m])))
    for name,data in (("cohorts",rows),("feature_stats",stats),("pilot_auc",aucs),("probe_folds",store["folds"])):
        pd.DataFrame(data).to_csv(name+".csv",index=False)
