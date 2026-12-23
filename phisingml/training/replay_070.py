import joblib


def replay():
    start = time.monotonic()
    bridge = np.load(verified("groups070.npy",BRIDGE["sha256"]),allow_pickle=False)
    y,g,tr,ca,va,pool,text,a = scale70(bridge)
    locked = joblib.load(verified(ANCHOR["artifact"],ANCHOR["sha256"]))
    assert locked["thresholds"]["b1"]==CUT022 and locked["policy_sha"]==ROOT["policy_sha"]
    ref = margins(locked["b1"],text[va],a[va])
    expected = locked["logistic"].predict_proba(ref)[:,1]
    rows = []
    def record(name,z,model):
        p = model.predict_proba(z)[:,1]
        flip = (p>=CUT022)!=(expected>=CUT022)
        row = dict(name=name,threshold=CUT022,flips=int(flip.sum()),
                   max_svm=np.max(abs(z[:,0]-ref[:,0])),max_tree=np.max(abs(z[:,1]-ref[:,1])),
                   max_score=np.max(abs(p-expected)),near_ref=int(sum(abs(expected-CUT022)<1e-8)),
                   near_flip=int(sum(flip&(abs(expected-CUT022)<1e-8))),
                   **stats(y[va],p>=CUT022,p))
        print("REPLAY",row,flush=True)
        rows.append(row)
        pd.DataFrame(rows).to_csv("replay.csv",index=False)
    record("artifact",ref,locked["logistic"])
    assert rows[0]["tp"]==802 and rows[0]["fp"]==60
    def calibrate(model):
        return dict(candidates())["interaction"].fit(margins(model,text[ca],a[ca]),y[ca])
    record("calibration_only",ref,calibrate(locked["b1"]))
    w = trial_weights("B",y[tr],a[tr])
    keep,tf,scaler,x = prepare(text[tr],a[tr])
    svm = LinearSVC(**CFG["svm"]).fit(x,y[tr],sample_weight=w)
    assert svm.n_iter_<svm.max_iter
    for name,steps in (("refit",[400]),("staged",[64,200,400])):
        trees = ExtraTreesClassifier(**CFG["forest"])
        for step in steps:
            trees.set_params(n_estimators=step).fit(a[tr],y[tr],sample_weight=w)
        bundle = keep,tf,scaler,svm,trees
        z = margins(bundle,text[va],a[va])
        record(name,z,calibrate(bundle))
        record(name+"_locked_cal",z,locked["logistic"])
    print("DONE",time.monotonic()-start,flush=True)


if __name__=="__main__":
    with threadpool_limits(limits=2):
        replay()
