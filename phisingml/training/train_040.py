import resource
import time
import sklearn
from scipy.sparse import hstack
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, brier_score_loss, confusion_matrix,
                             f1_score, roc_auc_score)
from sklearn.pipeline import make_pipeline, make_union
from sklearn.preprocessing import PolynomialFeatures, SplineTransformer, StandardScaler
from sklearn.svm import LinearSVC
from threadpoolctl import threadpool_limits

START = time.monotonic()


def assign(frame, ref):
    # Union across sources even for rows that will only be scored.
    parent = {}

    def root(k):
        parent.setdefault(k,k)
        while k!=parent[k]:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    def join(a,b):
        i,j = root(a),root(b)
        parent[max(i,j)] = min(i,j)

    for group,r in zip(frame.group[frame.source=="vn"],ref,strict=True):
        if r>=0:
            join(group,"ph_"+str(r))
    seen = {}
    for group,key in zip(frame.group,frame.key):
        join(group,seen.setdefault(key,group))
    component = frame.group.map(root)
    folds = component.map(lambda s:int(hashlib.sha256(("42:"+s).encode()).hexdigest(),16)%5)
    for col in (frame.group,frame.key,component):
        assert folds.groupby(col).nunique().max()==1
    return folds.to_numpy(),component.nunique()


def inputs():
    frame,sources,ref = run()
    for name,(x,num,labels,groups,ix) in sources.items():
        data = frame[frame.source==name]
        keep = ~data.blocked.to_numpy()
        assert keep.sum()==dict(ph=89726,vn=7269)[name]
        mat,idx = name+"-host.npz",name+"-rows.npz"
        assert (load_npz(verified(mat,OUTPUTS[mat]))!=x[keep]).nnz==0
        with np.load(verified(idx,OUTPUTS[idx])) as check:
            assert np.array_equal(check["row"],ix[keep])
            assert np.array_equal(check["numeric"],num[keep])
            assert np.array_equal(check["group"],data.group.to_numpy(dtype=str)[keep])
    folds,count = assign(frame,ref)
    return (frame,folds,count,vstack([s[0] for s in sources.values()],format="csr"),
            np.vstack([s[1] for s in sources.values()]))


def threshold(neg):
    assert len(neg)>0 and np.isfinite(neg).all()
    budget = (len(neg)-1)//50
    return np.nextafter(float(np.sort(neg)[-1-budget]),np.inf)


def metrics(y,pred,p,w):
    tn,fp,fn,tp = confusion_matrix(y,pred,labels=[0,1],sample_weight=w).ravel()
    bins = np.minimum((p*10).astype(int),9)
    ece = np.abs(np.bincount(bins,weights=w*(p-y))).sum()/w.sum()
    return dict(n=len(y),positive=int(y.sum()),negative=int(len(y)-y.sum()),
                tp=tp,fp=fp,tn=tn,fn=fn,recall=tp/(tp+fn),fpr=fp/(fp+tn),
                precision=tp/(tp+fp) if tp+fp else 0.,
                macro_f1=f1_score(y,pred,average="macro",sample_weight=w),
                pr_auc=average_precision_score(y,p,sample_weight=w),
                roc_auc=roc_auc_score(y,p,sample_weight=w),
                brier=brier_score_loss(y,p,sample_weight=w),ece=ece)


def calibrator():
    return make_pipeline(make_union(SplineTransformer(n_knots=5,degree=2,include_bias=False),
                       PolynomialFeatures(2,interaction_only=True,include_bias=False)),
                       LogisticRegression(C=10,max_iter=2000,random_state=42))


def fit(x,a,y,train,cal,valid,src,history,tag):
    tic = time.monotonic()
    cols = np.unique(x[train].indices)
    tf = TfidfTransformer().fit(x[train][:,cols])
    sc = StandardScaler().fit(a[train])

    def transform(ix):
        return hstack([tf.transform(x[ix][:,cols]),np.clip(sc.transform(a[ix]),-5,5)*.12],format="csr")

    svm = LinearSVC(**PARAMS["svm"]).fit(transform(train),y[train])
    assert svm.n_iter_<svm.max_iter
    forest = ExtraTreesClassifier(**PARAMS["forest"])
    for trees in range(100,401,100):
        forest.set_params(n_estimators=trees).fit(a[train],y[train])
        step = dict(**tag,svm_iter=int(svm.n_iter_),trees=trees,seconds=time.monotonic()-tic)
        print("FIT",step,flush=True)
        history.append(step)

    def margins(ix):
        return np.column_stack([svm.decision_function(transform(ix)),forest.predict_proba(a[ix])[:,1]])

    z = margins(cal)
    model = calibrator().fit(z,y[cal])
    it = int(model[-1].n_iter_.max())
    assert it<model[-1].max_iter
    pc = model.predict_proba(z)[:,1]
    limits = {s:threshold(pc[(src[cal]==s)&(y[cal]==0)]) for s in np.unique(src[cal])}
    cut = max(limits.values())
    for s in limits:
        neg = pc[(src[cal]==s)&(y[cal]==0)]
        assert 50*sum(neg>=cut)<len(neg)
    p = model.predict_proba(margins(valid))[:,1]
    info = dict(**tag,train=len(train),cal=len(cal),valid=len(valid),cut=cut,
                ph_limit=limits.get("ph"),vn_limit=limits.get("vn"),columns=len(cols),
                lr_iter=it,svm_iter=int(svm.n_iter_),trees=len(forest.estimators_),seconds=time.monotonic()-tic)
    print("CAL",info,flush=True)
    return p,info


def main():
    cfg = dict(run="040",spec="8fa1008",device="Kaggle CPU",seed=42,epoch="N/A",
               sklearn=sklearn.__version__,numpy=np.__version__,pandas=pd.__version__,
               params=PARAMS,calibrator=str(calibrator()),tfidf=TfidfTransformer().get_params(),
               numeric="StandardScaler clip 5 x0.12",columns=HOST["columns"],inputs=OUTPUTS,
               split011=LOCK["hashes"]["split011.npz"],vn005=PILOT["vn005.parquet"])
    print("CONFIG",cfg,flush=True)
    frame,folds,count,x,a = inputs()
    cfg.update(components=int(count),split_hash=hashlib.sha256(folds.astype("u1").tobytes()).hexdigest())
    print("VERIFIED",count,cfg["split_hash"],flush=True)
    src,y,blocked = (frame[k].to_numpy() for k in ("source","label","blocked"))
    weights = 1/frame.groupby(["source","key"]).key.transform("size").to_numpy()
    smoke = np.flatnonzero((folds==2)&~blocked&(src=="ph"))[:512]
    assert np.isfinite(StandardScaler().fit_transform(a[smoke])).all()
    rows,history,splits,hard = [],[],[],[]
    for mode in ("ph","vn","both"):
        eligible = ~blocked & ((src==mode)|(mode=="both"))
        scores = np.full(len(y),np.nan)
        decisions = np.zeros(len(y),bool)
        for i in range(5):
            tag = dict(mode=mode,fold=i)
            valid = np.flatnonzero(folds==i)
            cal = np.flatnonzero(eligible&(folds==(i+1)%5))
            train = np.flatnonzero(eligible&(folds!=i)&(folds!=(i+1)%5))
            assert np.isnan(scores[valid]).all()
            p,info = fit(x,a,y,train,cal,valid,src,history,tag)
            splits.append(info)
            scores[valid],decisions[valid] = p,p>=info["cut"]
            for s in ("ph","vn"):
                ix = valid[src[valid]==s]
                row = dict(**tag,source=s,view="all",threshold=info["cut"],
                           **metrics(y[ix],decisions[ix],scores[ix],np.ones(len(ix))))
                rows.append(row)
                print("OOF",row,flush=True)
        assert np.isfinite(scores).all()
        for s in ("ph","vn"):
            for view in ("all","unique","candidate","blocked"):
                ix = src==s
                if view in ("candidate","blocked"):
                    ix &= blocked==(view=="blocked")
                w = weights[ix] if view=="unique" else np.ones(sum(ix))
                rows.append(dict(mode=mode,fold=-1,source=s,view=view,threshold=None,
                                 **metrics(y[ix],decisions[ix],scores[ix],w)))
        print("POOLED",rows[-8],rows[-4],flush=True)
    for name,records in [("metrics",rows),("history",history),("splits",splits)]:
        pd.DataFrame(records).to_csv(name+".csv",index=False)
    cfg.update(seconds=time.monotonic()-START,peak_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
    Path("hyperparameters.json").write_text(json.dumps(cfg,indent=2,default=str))
    print("COMPLETE",cfg["seconds"],flush=True)


if __name__=="__main__":
    with threadpool_limits(limits=2):
        main()
