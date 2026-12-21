"""Fold-local support counts. No identifiers or predictions leave the job."""
import numpy as np
import pandas as pd


def bins035(x,fit):
    v = x[fit]
    if np.isin(v,[0,1]).all():
        return np.where(x==0,0,np.where(x==1,1,2)),["zero","one","other"],[]
    edges = np.unique(np.quantile(v,[0,.25,.5,.75,1]))
    ix = np.searchsorted(edges[1:-1],x,side="left")+1
    ix[x<edges[0]] = 0
    ix[x>edges[-1]] = 5
    return ix,["below","q1","q2","q3","q4","above"],edges.tolist()


def retained035(matrix,keep):
    total = np.asarray(matrix.sum(axis=1)).ravel()
    kept = np.asarray(matrix[:,keep].sum(axis=1)).ravel()
    assert ((kept>=0)&(kept<=total)).all()
    return np.select([total==0,2*kept<total,10*kept<9*total],[0,1,2],default=3)


def grid035(a):
    path = np.searchsorted([1,10,30],a[:,3])
    ix = 8*a[:,21].astype(int)+2*path+(a[:,4]>0)
    labels = [f"{scheme}_{length}_q{q}_s{s}" for scheme in ("http","https")
              for length in ("root","short","medium","long") for q in range(2) for s in range(2)]
    return 2*ix+(a[:,6]>0),labels


def coverage035(store,f,fit,held,models,y,g,a,old,new,pred):
    def emit(name,ix,labels,edges=None):
        for k,label in enumerate(labels):
            row = dict(fold=f,feature=name,cell=label,edges=json.dumps(edges))
            for target,suffix in enumerate(("neg","pos")):
                tr = fit[(ix[fit]==k)&(y[fit]==target)]
                m = (ix[held]==k)&(y[held]==target)
                err = m & (pred!=target)
                row["fit_"+suffix] = len(tr)
                row["groups_"+suffix] = len(np.unique(g[tr]))
                row["held_"+suffix] = int(m.sum())
                row["held_groups_"+suffix] = len(np.unique(g[held[m]]))
                row["error_groups_"+suffix] = len(np.unique(g[held[err]]))
                row["fn" if target else "fp"] = int(err.sum())
                row["tp" if target else "tn"] = int(m.sum()-err.sum())
            store["coverage"].append(row)

    emit("grid",*grid035(a))
    for j,name in enumerate(NAMES):
        emit(name,*bins035(a[:,j],fit))
    for name,mat,keep in (("lex022",old,models[0][0]),("host026",new,models[1][0])):
        end = mat.shape[1] if name=="lex022" else 2**20
        emit(name,retained035(mat[:,:end],keep[:end]),["empty","low","middle","high"])
    emit("path026",retained035(new[:,2**20:],models[1][0][2**20:]),["empty","low","middle","high"])
    log("COVERAGE",f,len(store["coverage"]))
