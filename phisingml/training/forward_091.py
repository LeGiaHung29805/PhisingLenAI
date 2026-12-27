"""Separate B3-only chronology. The ROOT URL pool has no verified time barrier."""
import numpy as np


def forward91(g, full, late, seed):
    from sklearn.model_selection import GroupKFold
    future = np.isin(g,np.unique(g[late]))
    early = np.flatnonzero(~future & full)
    held = np.flatnonzero(late & full)
    it = iter(GroupKFold(8,shuffle=True,random_state=seed).split(early,groups=g[early]))
    cal, tune = (early[next(it)[1]] for _ in range(2))
    learn = np.setdiff1d(early,np.r_[cal,tune])
    assert not late[early].any() and not np.isin(g[early],g[late]).any()
    return (learn,cal,tune,held),np.flatnonzero(full & (late|~future))


def timeline91(y, g, full, ids, x, features):
    axes = np.load(verified("axes066.npy",AXES["sha256"]),allow_pickle=False)
    assert axes[:,0].sum()==3730
    rows, loss, seals, histories, diffs = [], [], {}, [], []
    dest = Path("forward")
    dest.mkdir()
    for seed in SEEDS[1:]:
        blocks, used = forward91(g,full,axes[:,0],seed)
        learn, cal, tune, held = blocks
        def confirm():
            roles = {r:[(ids[j],str(g[j])) for j in block] for r,block in zip(ROLES,blocks,strict=True)}
            return check_split(roles,revision=LOCK["revision"],grouping="bridge-time-20250601",
                               seed=seed,fold=1,expected_ids=[ids[j] for j in used])
        for block in blocks:
            limit83(y[block])
        for arm, names in (ARMS | FORWARD_ONLY).items():
            proof = confirm()
            assert not cross81(g,blocks) and sum(z["n"] for z in proof["roles"].values())==len(used)
            matrix = np.column_stack([x]+[features[k] for k in names]).astype(np.float32)
            tree = catboost.CatBoostClassifier(**CB).fit(matrix[learn],y[learn])
            platt = LogisticRegression(C=10000,**LR).fit(logits83(tree,matrix[cal]),y[cal])
            losses = tree.get_evals_result()["learn"]["Logloss"]
            assert len(losses)==180 and np.isfinite(losses).all() and platt.n_iter_[0]<2000
            for i,value in enumerate(losses,1):
                loss.append(dict(arm=arm,seed=seed,iteration=i,loss=value))
            histories.append(dict(seed=seed,arm=arm,learn=len(learn),cal=len(cal),tune=len(tune),held=len(held),
                                  excluded=int(full.sum()-len(used)),trees=len(losses),iterations=int(platt.n_iter_[0])))
            tp,cp = dest/"tree.joblib",dest/"platt.joblib"
            joblib.dump(tree,tp,compress=2)
            joblib.dump(platt,cp,compress=2)
            def score(ix):
                return platt.predict_proba(logits83(tree,matrix[ix]))[:,1]
            st = score(tune)
            budget = limit83(y[tune])
            threshold = cut(y[tune],st,budget)
            def evidence():
                return dict(route="B3",model_sha=digest(tp),calibration_sha=digest(cp),
                            threshold=threshold,budget_per_mille=BUDGET83)
            rec = bind_cut(proof,**evidence())
            pin = pin_cut(rec)
            assert pin not in seals
            seals[pin] = dict(split=proof,cut=rec)
            with (dest/"pins.jsonl").open("a") as w:
                print(json.dumps(dict(seed=seed,arm=arm,pin=pin)),file=w)
            path = dest/"cuts.json"
            path.write_text(json.dumps(seals,sort_keys=True,allow_nan=False))
            print("FORWARD PIN",seed,arm,pin,flush=True)
            bound = json.loads(path.read_bytes())[pin]
            assert bound["split"]==confirm()
            verify_cut(bound["cut"],proof,pinned_sha=pin,**evidence())
            ph = score(held)
            for part,ix,z in (("tune",tune,st),("held",held,ph)):
                d = z>=threshold
                result = stats83(y[ix],z,d)
                if part=="tune":
                    assert result["fp"]<=budget
                rows.append(dict(arm=arm,seed=seed,fold=1,part=part,cut_sha256=pin,
                                 split_sha256=_digest(proof),**evidence(),**result))
            if arm=="base":
                baseline = d
            diffs.append(dict(arm=arm,seed=seed,**changes88(y[held],g[held],baseline,d,np.ones(len(d),bool))))
            print("FORWARD HELD",arm,seed,result,flush=True)
            tp.unlink()
            cp.unlink()
    for name, items in (("folds",rows),("history",histories),("loss",loss),("changes",diffs)):
        pd.DataFrame(items).to_csv(dest/(name+".csv"),index=False)
