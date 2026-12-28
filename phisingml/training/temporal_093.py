"""B3 temporal controls. No held outcome is used to select donor groups or a cut."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import json
import time

import catboost
import joblib
import numpy as np
import pandas as pd
import sklearn
from scipy.special import logit
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, f1_score, roc_auc_score
from sklearn.model_selection import GroupKFold
from threadpoolctl import threadpool_limits

if "RUN93" not in globals():
    from .leakage_guard import ROLES, _digest, check_split, verify_cut, bind_cut, pin_cut
    from .forward_091 import forward91
    from .nested_083 import limit83, stats83, logits83
    from .matrix_088 import changes88, boot88
    from .fusion_046 import cut
    from .audit_081 import cross81
    from .templates_065 import partitions65, combined_groups
    from phisingml.datasets.prepare_059 import signature

ARMS = ("OOO", "MOO", "OMO", "OOM", "MMO", "MOM", "OMM", "MMM", "SMALL", "PLUS")
PAIRS = [(k, "OOO") for k in ARMS[1:]] + [
    ("OOO", "SMALL"), ("MOO", "SMALL"), ("PLUS", "MOO"),
    ("MMO", "OMO"), ("MOM", "OOM"), ("MMM", "OMM"),
    ("MMO", "MOO"), ("OMM", "OOM"), ("MMM", "MOM"),
    ("MOM", "MOO"), ("OMM", "OMO"), ("MMM", "MMO"),
]


def verified(name, expected):
    path, = Path("/kaggle/input").rglob(name)
    with path.open("rb") as f:
        import hashlib
        assert hashlib.file_digest(f, "sha256").hexdigest() == expected, name
    return path


def group_order93(reference, numeric):
    # 006 and 091 encoded IDs as strings. np.unique assigns group codes in sorted order.
    assert reference.dtype.kind == "U" and np.array_equal(reference,numeric.astype(str))
    return reference


def inputs93():
    frame = pd.read_parquet(verified("phresh005.parquet", BASE_FILES["phresh005.parquet"]),
                             filters=[("split","=","train")],
                             columns=["group_id","label","features","coverage"])
    assert signature(frame) == INFO["signature"] and len(frame) == 10889
    full = frame.coverage.to_numpy() == 62
    assert full.sum() == 10787
    y = frame.label.to_numpy(dtype=int)
    x = np.full((len(y),62),np.nan,dtype=np.float32)
    x[full] = np.stack(frame.features[full])
    assert np.isfinite(x[full]).all() and np.isin(y,[0,1]).all()
    with np.load(verified("intl-keys.npz", BASE_FILES["intl-keys.npz"]),allow_pickle=False) as keys:
        ix = np.flatnonzero(keys["splits"] == "train")
        original = group_order93(keys["groups"][ix],frame.group_id.to_numpy())
    ids = [INFO["split"]+"/"+str(i) for i in ix]
    partitions = partitions65(full,x[full])
    bridge = np.load(verified("groups070.npy",BRIDGE["sha256"]),allow_pickle=False)
    g = combined_groups(original,full,partitions["dom"])
    g = combined_groups(g,np.ones(len(y),bool),bridge)
    assert len(np.unique(g))==8321 and len(np.unique(g[full]))==8232
    axes = np.load(verified("axes066.npy",AXES["sha256"]),allow_pickle=False)
    assert axes.shape==(len(y),3) and axes.dtype==bool and axes.sum(0).tolist()==AXES["counts"]
    # Each retained template, original group and bridge maps to exactly one final group.
    for origin, linked in [(frame.group_id.to_numpy(),g),(bridge,g)] + [
            (partitions[k],g[full]) for k in ("html","visible","dom")]:
        assert len(set(zip(origin,linked,strict=True))) == len(np.unique(origin))
    return x, y, g, full, axes, ids


def strata93(ix,g,y):
    by_group = defaultdict(list)
    for j in ix:
        by_group[int(g[j])].append(j)
    bins = defaultdict(list)
    for members in by_group.values():
        ordered = np.asarray(sorted(members,key=lambda j:y[j]),dtype=int)
        n = int(y[ordered].sum())
        bins[len(ordered)-n,n].append(ordered)
    return bins


def match93(early, available, held, g, y, seed, fold):
    """A group can only donate once. No labels outside early and available are accessed."""
    assert cross81(g,[*early,available,held])==0
    rng = np.random.default_rng([93,seed,fold])
    donors = strata93(available,g,y)
    for pool in donors.values():
        rng.shuffle(pool)
    chosen = []
    for before in early:
        slots = strata93(before,g,y)
        positions = {v:i for i,v in enumerate(before)}
        after = before.copy()
        for cell,units in sorted(slots.items()):
            rng.shuffle(units)
            pool = donors[cell]
            for group in units[:min(len(pool),len(units)//4)]:
                replacement = pool.pop()
                after[[positions[j] for j in group]] = replacement
        assert np.array_equal(y[before],y[after])
        assert {k:len(v) for k,v in slots.items()} == {k:len(v) for k,v in strata93(after,g,y).items()}
        chosen.append(after)
    assert cross81(g,[*chosen,held])==0
    diff = early[0]!=chosen[0]
    plans = {name:tuple(chosen[j] if bit=="M" else early[j] for j,bit in enumerate(name))+(held,)
             for name in ARMS[:8]}
    plans["SMALL"] = (early[0][~diff],early[1],early[2],held)
    plans["PLUS"] = (np.r_[early[0],chosen[0][diff]],early[1],early[2],held)
    return plans


def proof93(ids,g,blocks,seed,fold,reference=False):
    roles = {role:[(ids[i],str(g[i])) for i in idx] for role,idx in zip(ROLES,blocks,strict=True)}
    used = np.unique(np.concatenate(blocks))
    assert cross81(g,blocks)==0
    return check_split(roles,revision=INFO["revision"],grouping="bridge-time-20250601" if reference
                       else "bridge-time-paired-093",seed=seed,fold=fold,expected_ids=[ids[j] for j in used])


def slices93(x,axes,g,keep):
    _,other,unknown = axes.T
    scheme, path = x[:,21]==1, x[:,3]>1
    masks = dict(late=keep,en=~(other|unknown),other=other,unknown=unknown,
                 https_root=scheme & ~path, https_path=scheme & path,
                 http_root=~scheme & ~path, http_path=~scheme & path,
                 without_largest=g!=np.bincount(g[keep]).argmax())
    return {k:v & keep for k,v in masks.items() if (v & keep).any()}


def persist93(path,estimator):
    joblib.dump(estimator,path,compress=2)
    return joblib.load(path),sha256(path.read_bytes()).hexdigest()


def membership93(idx):
    return sha256(np.asarray(idx,dtype="<i8").tobytes()).hexdigest()


def fit93(x,y,arm,blocks,seed,k,trees,platt,out):
    learn,cal,tune,_ = blocks
    for idx in (learn,cal,tune):
        limit83(y[idx])
    tr = membership93(learn)
    ca = membership93(cal)
    if tr not in trees:
        t0 = time.monotonic()
        tree = catboost.CatBoostClassifier(**CB).fit(x[learn],y[learn])
        losses = tree.get_evals_result()["learn"]["Logloss"]
        assert len(losses)==tree.tree_count_==180 and np.isfinite(losses).all()
        path = Path("tree-"+tr+".joblib")
        tree, model_sha = persist93(path,tree)
        trees[tr] = (tree,model_sha,path)
        for i,value in enumerate(losses,1):
            out["loss"].append(dict(seed=seed,fold=k,arm=arm,iteration=i,loss=value))
        row = dict(seed=seed,fold=k,arm=arm,learn_sha=tr,model_sha=model_sha,learn=len(learn),
                   positive=int(y[learn].sum()),iterations=len(losses),seconds=time.monotonic()-t0,
                   **{"loss_"+str(i):losses[i-1] for i in (1,60,120,180)})
        out["history"].append(row)
        print("FIT",row,flush=True)
    tree,model_sha,tree_path = trees[tr]
    if (tr,ca) not in platt:
        model = LogisticRegression(**PLATT).fit(logits83(tree,x[cal]),y[cal])
        assert model.n_iter_[0] < PLATT["max_iter"] and model.coef_[0,0] > 0
        path = Path("platt-"+tr+"-"+ca+".joblib")
        model, cal_sha = persist93(path,model)
        platt[tr,ca] = (model,cal_sha,path)
        out["calibration"].append(dict(seed=seed,fold=k,arm=arm,learn_sha=tr,cal_sha=ca,
                         calibration_sha=cal_sha,n=len(cal),positive=int(y[cal].sum()),
                         iterations=int(model.n_iter_[0]),slope=model.coef_[0,0],intercept=model.intercept_[0]))
    model,cal_sha,platt_path = platt[tr,ca]
    return tree,model,model_sha,cal_sha,tree_path,platt_path


def fold93(seed,k,plans,x,y,g,late,ids,out,seals,pred,score):
    trees,platt = {},{}
    held = plans["OOO"][-1]
    assert np.all(late[held])
    proofs = {}
    for arm,blocks in plans.items():
        assert np.array_equal(blocks[-1],held)
        proofs[arm] = proof93(ids,g,blocks,seed,k)
        for original,idx,role in zip(plans["OOO"],blocks,ROLES,strict=True):
            if role!="held" and arm in ARMS[:8]:
                assert np.array_equal(y[idx],y[original]) and len(set(g[idx]))==len(set(g[original]))
            assert np.all(late[idx] == ~np.isin(idx,original)) if role!="held" else late[idx].all()
            nlate = late[idx]
            out["roles"].append(dict(seed=seed,fold=k,arm=arm,role=role,order_sha=membership93(idx),
                        groups=len(np.unique(g[idx])),late_rows=int(nlate.sum()),
                        late_groups=len(np.unique(g[idx[nlate]])),
                        **proofs[arm]["roles"][role]))
            if role!="held":
                out["roles"][-1].update(positive=int(y[idx].sum()),late_positive=int(y[idx[nlate]].sum()))
    for role in ROLES[:3]:
        assert len({p["roles"][role]["members_sha256"] for p in proofs.values()})==(4 if role=="learn" else 2)
    jobs = {}
    for arm,blocks in plans.items():
        tree,pl,ms,cs,tp,cp = fit93(x,y,arm,blocks,seed,k,trees,platt,out)
        tune = blocks[2]
        st = pl.predict_proba(logits83(tree,x[tune]))[:,1]
        budget = limit83(y[tune])
        threshold = cut(y[tune],st,budget)
        args = dict(route="B3",model_sha=ms,calibration_sha=cs,
                    threshold=threshold,budget_per_mille=BUDGET83)
        rec = bind_cut(proofs[arm],**args)
        pin = pin_cut(rec)
        assert pin not in seals
        seals[pin] = dict(split=proofs[arm],cut=rec)
        jobs[arm] = tree,pl,tp,cp,budget,threshold,st,pin
        with Path("pins.jsonl").open("a") as dst:
            print(json.dumps(dict(seed=seed,fold=k,arm=arm,pin=pin)),file=dst)
    assert len(trees)==4 and len(platt)==6
    file = Path("cuts.json")
    file.write_text(json.dumps(seals,sort_keys=True,allow_nan=False))
    saved = json.loads(file.read_bytes())
    print("LOCK BEFORE HELD",seed,k,{key:(job[5],job[7]) for key,job in jobs.items()},flush=True)
    for arm,(tree,pl,tp,cp,budget,threshold,st,pin) in jobs.items():
        proof = proof93(ids,g,plans[arm],seed,k)
        record = saved[pin]
        assert proof == record["split"]
        args = dict(route="B3",model_sha=sha256(tp.read_bytes()).hexdigest(),
                    calibration_sha=sha256(cp.read_bytes()).hexdigest(),
                    threshold=threshold,budget_per_mille=BUDGET83)
        verify_cut(record["cut"],proof,pinned_sha=pin,**args)
        ph = pl.predict_proba(logits83(tree,x[held]))[:,1]
        assert np.isnan(score[arm][held]).all()
        score[arm][held],pred[arm][held] = ph,ph>=threshold
        for part,idx,z in (("tune",plans[arm][2],st),("held",held,ph)):
            row = stats83(y[idx],z,z>=threshold)
            if part=="tune":
                assert row["fp"]<=budget
            out["folds"].append(dict(seed=seed,fold=k,arm=arm,part=part,tune_cap=budget,
                            cut_sha256=pin,split_sha256=_digest(proof),**args,**row))
    for _,_,path in [*trees.values(),*platt.values()]:
        path.unlink()


def run93():
    start = time.monotonic()
    assert __debug__ and not Path("pins.jsonl").exists()
    assert (sklearn.__version__,catboost.__version__,np.__version__)==VERSIONS
    cfg = dict(run="093",spec=SPEC,commit=RUN93,revision=INFO["revision"],split_hash=INFO["split"],
               device="CPU",epochs=None,cat_params=CB,platt=PLATT,versions=VERSIONS,seeds=SEEDS,
               outer=5,inner=8,features=62,budget_per_mille=BUDGET83,group_fraction=.25,arms=ARMS,
               cutoff="2025-06-01",input_sha={**BASE_FILES,"axes066.npy":AXES["sha256"],
               "groups070.npy":BRIDGE["sha256"],"templates065.npy":PARTITIONS["sha256"]},
               bootstrap=2000,bootstrap_seed=8747)
    print("CONFIG",json.dumps(cfg),flush=True)
    rng = np.random.default_rng(93)
    fixture = rng.normal(size=(40,3))
    smoke = catboost.CatBoostClassifier(**{**CB,"iterations":2}).fit(fixture,np.arange(40)%2)
    assert smoke.tree_count_==2 and smoke.get_all_params()["task_type"]=="CPU"
    print("SMOKE CPU OK",flush=True)
    x,y,g,full,axes,ids = inputs93()
    late = axes[:,0]
    keep = late & full
    assert keep.sum()==3704
    masks = slices93(x,axes,g,keep)
    output = defaultdict(list)
    seals = {}
    delta = defaultdict(list)
    for seed in SEEDS:
        roles,used = forward91(g,full,late,seed)
        prior = proof93(ids,g,roles,seed,1,reference=True)
        print("ROLE PROOF",seed,len(used),_digest(prior),REFERENCE[seed],flush=True)
        assert len(used)==9931 and _digest(prior)==REFERENCE[seed]
        target = roles[3]
        assert np.array_equal(target,np.flatnonzero(keep))
        pred = {name:np.zeros(len(g),bool) for name in ARMS}
        score = {name:np.full(len(g),np.nan) for name in ARMS}
        splitter = GroupKFold(5,shuffle=True,random_state=seed)
        for k,(other,held) in enumerate(splitter.split(target,groups=g[target]),1):
            plans = match93(roles[:3],target[other],target[held],g,y,seed,k)
            fold93(seed,k,plans,x,y,g,late,ids,output,seals,pred,score)
        for arm in ARMS:
            assert np.array_equal(np.isfinite(score[arm]),keep)
            for tag,mask in masks.items():
                row = stats83(y[mask],score[arm][mask],pred[arm][mask])
                output["metrics"].append(dict(seed=seed,arm=arm,route="B3",subset=tag,
                                  groups=len(np.unique(g[mask])),**row))
                if tag=="late":
                    print("HELD",seed,arm,row,flush=True)
        for right,left in PAIRS:
            delta[right,left].append(pred[right].astype(int)-pred[left].astype(int))
            for tag,mask in masks.items():
                output["changes"].append(dict(seed=seed,arm=right,reference=left,subset=tag,
                            **changes88(y,g,pred[left],pred[right],mask)))
    for (right,left),changes in delta.items():
        output["bootstrap"].append(dict(arm=right,reference=left,**boot88(y,g,changes,keep)))
    assert len(seals)==250 and len(output["history"])==100 and len(output["calibration"])==150
    for name,rows in output.items():
        pd.DataFrame(rows).to_csv(name+".csv",index=False)
    cfg.update(seconds=time.monotonic()-start,pins=len(seals),fits=len(output["history"]),
               calibration_fits=len(output["calibration"]),held=int(keep.sum()),
               groups=len(np.unique(g[keep])),positive=int(y[keep].sum()))
    Path("config093.json").write_text(json.dumps(cfg,indent=2))
    print("DONE 093",cfg["seconds"],cfg["pins"],flush=True)
