"""Strictly nested pilot evaluation. No historical model or cut inputs."""

import numpy as np
from pathlib import Path
import json
import time
import hashlib

if "CFG" not in globals():
    from .leakage_guard import (ROLES, LeakageError, check_split, bind_cut, verify_cut,
                                pin_cut, _digest, _require)
    from .fusion_046 import cut
    from sklearn.metrics import roc_auc_score, average_precision_score, f1_score

BUDGET83 = 15
ROUTES83 = ("B1", "B3", "W50")


def limit83(y):
    _require(set(np.unique(y)) == {0, 1}, "both labels required")
    return (BUDGET83 * int((y == 0).sum()) - 1) // 1000


def routes83(p, q, full):
    _require(p.shape == q.shape == full.shape and full.dtype == bool, "shape mismatch")
    for v in (p, q[full]):
        _require(np.all((v >= 0) & (v <= 1)), "invalid scores")
    _require(np.isnan(q[~full]).all(), "unexpected HTML scores")
    return {"B1": p, "B3": q, "W50": np.where(full, (p + q) / 2, p)}


def decisions83(scores, full, cuts):
    b1 = scores["B1"] >= cuts["B1"]
    return {"B1": b1, "B3": full & (scores["B3"] >= cuts["B3"]),
            "W50": np.where(full, scores["W50"] >= cuts["W50"], b1)}


def tune83(y, full, scores):
    total, html = limit83(y), limit83(y[full])
    b1 = cut(y, scores["B1"], total)
    fp = int(((scores["B1"] >= b1) & ~full & (y == 0)).sum())
    _require(fp <= total, "fallback overspent")
    cuts = dict(B1=b1, B3=cut(y[full], scores["B3"][full], html),
                W50=cut(y[full], scores["W50"][full], total - fp))
    caps = dict(B1=total, B3=html, W50=total)
    for key, d in decisions83(scores, full, cuts).items():
        _require(int(d[y == 0].sum()) <= caps[key], "tune budget exceeded")
    return cuts, caps, fp


def stats83(y, p, d):
    _require(len(y) and np.isfinite(p).all(), "invalid subset")
    pos = y == 1
    a, b = int(pos.sum()), int((~pos).sum())
    tp, fp = int(d[pos].sum()), int(d[~pos].sum())
    bins = np.minimum((p * 10).astype(int), 9)
    row = dict(n=len(y), positive=a, negative=b, tp=tp, fp=fp, fn=a-tp, tn=b-fp,
               recall=tp/a if a else None, fpr=fp/b if b else None,
               precision=tp/(tp+fp) if tp+fp else None,
               brier=float(np.mean((p-y)**2)), ece=float(np.abs(np.bincount(bins, weights=p-y)).sum()/len(y)))
    if a and b:
        row.update(auc=roc_auc_score(y, p), ap=average_precision_score(y, p),
                   macro_f1=f1_score(y, d, average="macro"), pass80=5*tp >= 4*a and 50*fp < b,
                   pass90=10*tp >= 9*a and 50*fp < b)
    return row


def proof83(ids, groups, seed, fold, blocks):
    rows = {r: [(ids[i], str(groups[i])) for i in ix]
            for r, ix in zip(ROLES, blocks, strict=True)}
    proof = check_split(rows, revision=LOCK["revision"], grouping="bridge", seed=seed,
                        fold=fold, expected_ids=ids)
    _require(proof == PROOFS83[seed, fold], "split differs from 082")
    return proof


def preflight83(y, orig, full, x, bridge, ids, out):
    parts = partitions65(full, x[full])
    dom = combined_groups(orig, full, parts["dom"])
    g = combined_groups(dom, np.ones(len(y), bool), bridge)
    _require(len(np.unique(g)) == 8321 and len(ids) == len(y), "pilot mismatch")
    levels = dict(original=orig, merged=g, bridge=bridge)
    for tag in ("html", "visible", "dom"):
        levels[tag] = np.full(len(y), -1, dtype=np.int64)
        levels[tag][full] = parts[tag]
    splits = {}
    for seed in SEEDS[1:]:
        seen = np.zeros(len(y), int)
        for k, *blocks in splits_for(g, seed):
            proof = proof83(ids, g, seed, k, blocks)
            for tag, keys in levels.items():
                use = blocks if tag in ("original", "merged", "bridge") else [i[full[i]] for i in blocks]
                _require(cross81(keys, use) == 0, "group overlap " + tag)
            for role, ix in zip(ROLES, blocks, strict=True):
                # Only class presence and support are audited here, never a scoring decision.
                limit83(y[ix])
                limit83(y[ix[full[ix]]])
                _require(hash70(ix) == SPLIT[seed, k, role], "unexpected membership")
                out["splits"].append(dict(seed=seed, fold=k, role=role, sha256=hash70(ix),
                                          groups=len(np.unique(g[ix])), html=int(full[ix].sum()),
                                          positive=int(y[ix].sum()), **proof["roles"][role]))
            seen[blocks[-1]] += 1
            splits[seed, k] = blocks
        _require((seen == 1).all(), "bad held coverage")
    _require(len(splits) == 25, "incomplete folds")
    return g, splits


def pool83(bridge, text, a):
    """Index the 011 training partition before selecting labels or feature rows."""
    def path(name):
        return verified(name, LOCK["hashes"][name])
    z = np.load(path("split011.npz"), allow_pickle=False)
    tags, groups, pilot = z["splits"], z["groups"], z["pilot"]
    tr = np.flatnonzero(tags == "train")
    ix = tr[~np.isin(groups[tr], bridge)]
    # Hash in the same coordinate system as 070. Only split tags are used here.
    positions = np.flatnonzero(np.isin(tags, ["train", "calibration", "validation"]))
    pool = np.searchsorted(positions, ix)
    _require(len(tr) == 89827 and len(ix) == 77243 and hash70(pool) == POOL_SHA,
             "wrong ROOT pool")
    _require((pilot[ix] < 0).all() and not np.intersect1d(groups[ix], bridge).size,
             "ROOT pilot overlap")
    _require(not np.intersect1d(groups[ix], groups[tags != "train"]).size, "outside train")
    y = z["labels"][ix]
    fresh = np.flatnonzero(pilot < 0)
    loc = np.searchsorted(fresh, ix)
    _require(np.array_equal(fresh[loc], ix), "lexical alignment")
    lex = load_npz(path("lex011.npz"))[loc]
    num = np.load(path("numeric011.npy"), mmap_mode="r", allow_pickle=False)[ix]
    lex, num = apply_patch(lex, num, patches(["dev020"]), np.ones(len(ix), bool))
    _require(int(y.sum()) == 18900 and int(((y == 0) & (num[:, 3] == 1)).sum()) == 10253,
             "ROOT population")
    prior = set(fingerprints(lex.copy(), num))
    _require(prior.isdisjoint(fingerprints(text.copy(), a)), "pool feature overlap")
    return lex, num, y, dict(pool_sha=POOL_SHA, rows=len(ix), positive=int(y.sum()),
                             groups=len(np.unique(groups[ix])), group_overlap=0,
                             feature_overlap=0, train_ids_sha=hash70(ix))


def fit_root83(train, a, y, cfg):
    tick = time.monotonic()
    w = weights77(trial_weights("B", y, a), y, a, 2)
    keep, tf, scaler, matrix = prepare(train, a)
    df = np.asarray((train > 0).sum(axis=0)).ravel()
    np.testing.assert_array_equal(keep, df >= 2)
    np.testing.assert_allclose(tf.idf_, np.log((1+len(y))/(1+df[keep]))+1, rtol=1e-6)
    np.testing.assert_allclose(scaler.mean_, a.astype(float).mean(axis=0), atol=1e-10)
    np.testing.assert_allclose(scaler.var_, a.astype(float).var(axis=0), atol=1e-10)
    _require(keep.sum() == 425605 and a.shape[1] == 28, "B1 schema")
    print("FIT ROOT learn", len(y), "weights", w.min(), w.max(), flush=True)
    svm = LinearSVC(**CFG["svm"]).fit(matrix, y, sample_weight=w)
    trees = ExtraTreesClassifier(**CFG["forest"]).fit(a, y, sample_weight=w)
    _require(svm.n_iter_ < svm.max_iter and len(trees.estimators_) == 400, "B1 convergence")
    bundle = keep, tf, scaler, svm, trees
    np.testing.assert_allclose(margins(bundle, train[:12], a[:12])[:, 0],
                               svm.decision_function(matrix[:12]), rtol=1e-6, atol=1e-6)
    cfg["B1_fit"] = dict(svm_iterations=int(svm.n_iter_), trees=len(trees.estimators_),
                         idf=int(keep.sum()), seconds=time.monotonic()-tick,
                         weight_min=float(w.min()), weight_max=float(w.max()))
    print("B1 FIT", cfg["B1_fit"], flush=True)
    return bundle


def logits83(tree, x):
    return logit(np.clip(tree.predict_proba(x)[:, 1], 1e-7, 1-1e-7))[:, None]


def fit_fold83(seed, k, learn, cal, y, full, x, raw, out):
    start = time.monotonic()
    tr, ca = learn[full[learn]], cal[full[cal]]
    url = dict(candidates())["interaction"].fit(raw(cal), y[cal])
    tree = catboost.CatBoostClassifier(**CB).fit(x[tr], y[tr])
    platt = LogisticRegression(C=10000, **LR).fit(logits83(tree, x[ca]), y[ca])
    it1, it3 = int(url[-1].n_iter_[0]), int(platt.n_iter_[0])
    _require(max(it1, it3) < 2000 and tree.tree_count_ == 180, "fold convergence")
    losses = tree.get_evals_result()["learn"]["Logloss"]
    _require(len(losses) == 180 and np.isfinite(losses).all(), "incomplete loss")
    for i, loss in enumerate(losses, 1):
        out["loss"].append(dict(seed=seed, fold=k, iteration=i, logloss=loss))
    item = dict(seed=seed, fold=k, learn_html=len(tr), cal=len(cal), cal_html=len(ca),
                b1_iteration=it1, b3_iteration=it3, trees=len(losses),
                seconds=time.monotonic()-start,
                **{"loss_"+str(i): losses[i-1] for i in (1, 60, 120, 180)})
    print("FOLD FIT", item, flush=True)
    out["history"].append(item)
    return dict(B3=tree, cal1=url, cal3=platt)


def scores83(ix, raw, models, x, full):
    mask = full[ix]
    p = models["cal1"].predict_proba(raw(ix))[:, 1]
    q = np.full(len(ix), np.nan)
    q[mask] = models["cal3"].predict_proba(logits83(models["B3"], x[ix[mask]]))[:, 1]
    return routes83(p, q, mask)


def hashes83(files):
    return {key: digest(path) for key, path in files.items()}


def evidence83(route, hashes, threshold, b1_pin):
    if route == "W50":
        model = _digest([hashes["B1"], hashes["B3"], "mean-50-50"])
        cal = _digest([hashes["cal1"], hashes["cal3"], b1_pin])
    else:
        model = hashes[route]
        cal = hashes["cal"+route[-1]]
    return dict(route=route, model_sha=model, calibration_sha=cal, threshold=threshold,
                budget_per_mille=BUDGET83)


def seal83(proof, hashes, cuts, seals, pins, name):
    for route in ROUTES83:
        actual = evidence83(route, hashes, cuts[route], pins.get("B1"))
        cut_record = bind_cut(proof, **actual)
        pin = pin_cut(cut_record)
        _require(pin not in seals, "duplicate seal")
        pins[route] = pin
        seals[pin] = dict(split=proof, cut=cut_record)
    with Path("pins.jsonl").open("a") as stream:
        print(json.dumps(dict(name=name, pins=pins, files=hashes)), file=stream)
    Path("cuts.json").write_text(json.dumps(seals, sort_keys=True, allow_nan=False))
    print("LOCK BEFORE HELD", name, cuts, pins, flush=True)


def verify83(proof, files, cuts, pins):
    saved = json.loads(Path("cuts.json").read_bytes())
    hashes = hashes83(files)
    rows = {}
    for key in ROUTES83:
        entry = saved[pins[key]]
        _require(entry["split"] == proof, "sealed roles changed")
        actual = evidence83(key, hashes, cuts[key], pins["B1"])
        verify_cut(entry["cut"], proof, pinned_sha=pins[key], **actual)
        rows[key] = dict(**actual, cut_sha256=pins[key], split_sha256=_digest(proof),
                         fallback_pin=pins["B1"] if key == "W50" else "")
    return rows


def fold83(seed, k, blocks, ids, g, y, full, text, a, x, root, root_path, out, seals):
    learn, cal, tune, held = blocks
    proof = proof83(ids, g, seed, k, blocks)
    name = f"{seed}-{k}"

    def raw(ix):
        return margins(root, text[ix], a[ix])

    models = fit_fold83(seed, k, learn, cal, y, full, x, raw, out)
    files = {"B1": root_path}
    for key, model in models.items():
        files[key] = Path(f"{name}-{key}.joblib")
        joblib.dump(model, files[key], compress=2)
    models = {key: joblib.load(files[key]) for key in models}
    st = scores83(tune, raw, models, x, full)
    cuts, caps, fallback = tune83(y[tune], full[tune], st)
    pins = {}
    seal83(proof, hashes83(files), cuts, seals, pins, name)
    verified = verify83(proof83(ids, g, seed, k, blocks), files, cuts, pins)
    sh = scores83(held, raw, models, x, full)
    for part, ix, scores in (("tune", tune, st), ("held", held, sh)):
        d = decisions83(scores, full[ix], cuts)
        for key in ROUTES83:
            use = full[ix] if key == "B3" else np.ones(len(ix), bool)
            row = stats83(y[ix][use], scores[key][use], d[key][use])
            miss_fp = int(((~full[ix]) & d[key] & (y[ix] == 0)).sum())
            if part == "tune":
                _require(row["fp"] <= caps[key], "tune cap")
                if key == "W50":
                    _require(miss_fp == fallback, "fallback accounting")
            out["folds"].append(dict(seed=seed, fold=k, part=part, tune_cap=caps[key],
                                     missing_fp=miss_fp, **verified[key], **row))
    return sh, d


def run83():
    import resource
    start = time.monotonic()
    _require(__debug__ and sklearn.__version__ == CFG["sklearn"] and
             catboost.__version__ == CFG["catboost"], "unexpected runtime")
    cfg = dict(commit=COMMIT83, spec="d97da99", device="CPU", epochs=None,
               sklearn=sklearn.__version__, catboost=catboost.__version__, numpy=np.__version__,
               revision=LOCK["revision"], split_hash=CFG["pilot_split"], seeds=SEEDS[1:],
               outer=5, inner=8, budget_per_mille=BUDGET83, root_negative=2, nonroot_positive=3,
               svm=CFG["svm"], forest=CFG["forest"], cat_params=CB, platt=dict(C=10000, **LR),
               calibrator=str(dict(candidates())["interaction"]), weights=[0.5, 0.5],
               tfidf_min_df=2, sublinear_tf=True, scale=0.12, clip=5)
    print("CONFIG", json.dumps(cfg), flush=True)
    _require(not Path("pins.jsonl").exists(), "unexpected prior pins")
    # A small fixture tests ties and a fallback false positive before any fits.
    sy = np.r_[np.zeros(100, int), 1, 1]
    sf = np.arange(len(sy)) != 0
    sp = np.r_[0.99, np.full(99, 0.1), 0.9, 0.1]
    _, _, miss = tune83(sy, sf, routes83(sp, np.where(sf, sp, np.nan), sf))
    _require(miss == 1, "smoke failed")
    out = {key: [] for key in ("splits", "history", "loss", "folds", "metrics")}
    y, orig, full, text, a, x = inputs()
    key_file = np.load(verified("intl-keys.npz", PILOT["intl-keys.npz"]), allow_pickle=False)
    ids = [CFG["pilot_split"]+"/"+str(i) for i in np.flatnonzero(key_file["splits"] == "train")]
    bridge = np.load(verified("groups070.npy", BRIDGE["sha256"]), allow_pickle=False)
    g, splits = preflight83(y, orig, full, x, bridge, ids, out)
    tr, num, labels, cfg["pool"] = pool83(bridge, text, a)
    print("25 SPLITS + POOL OK", cfg["pool"], flush=True)
    root_path = Path("root083.joblib")
    joblib.dump(fit_root83(tr, num, labels, cfg), root_path, compress=2)
    del tr, num, labels
    cfg["root_sha"] = digest(root_path)
    root = joblib.load(root_path)
    core = cells(a)[0]
    masks = {"all": np.ones(len(y), bool), "html": full, "missing": ~full}
    for i, name in enumerate(("http_root", "http_path", "https_root", "https_path")):
        masks[name] = (core == i) & full
    seals, private = {}, {}
    for seed in SEEDS[1:]:
        seen = np.zeros(len(y), int)
        scores = {r: np.full(len(y), np.nan) for r in ROUTES83}
        pred = {r: np.zeros(len(y), bool) for r in ROUTES83}
        for k in range(1, 6):
            blocks = splits[seed, k]
            held = blocks[-1]
            _require(not seen[held].any() and digest(root_path) == cfg["root_sha"], "held or model changed")
            probs, decisions = fold83(seed, k, blocks, ids, g, y, full, text, a, x,
                                      root, root_path, out, seals)
            for key in ROUTES83:
                scores[key][held] = probs[key]
                pred[key][held] = decisions[key]
            seen[held] += 1
        _require((seen == 1).all() and np.array_equal(pred["B1"][~full], pred["W50"][~full]),
                 "held coverage or fallback")
        for key in ROUTES83:
            private[f"p_{seed}_{key}"] = scores[key]
            private[f"d_{seed}_{key}"] = pred[key]
            for subset, mask in masks.items():
                if key == "B3" and subset in ("all", "missing"):
                    continue
                row = stats83(y[mask], scores[key][mask], pred[key][mask])
                out["metrics"].append(dict(seed=seed, route=key, subset=subset, **row))
                if subset in ("all", "html"):
                    print("HELD", seed, key, subset, row, flush=True)
    _require(len(seals) == 75 and len(out["folds"]) == 150, "incomplete scoring")
    np.savez_compressed("paired083.npz", **private)
    for name, rows in out.items():
        pd.DataFrame(rows).to_csv(name+".csv", index=False)
    cfg.update(seconds=time.monotonic()-start, peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
               paired_sha=digest(Path("paired083.npz")), pin_file_sha=digest(Path("pins.jsonl")),
               seals=len(seals), splits=len(splits), epochs_note="Estimator iterations, no neural epochs")
    Path("config083.json").write_text(json.dumps(cfg, indent=2))
    print("DONE", cfg["seconds"], "seconds", cfg["seals"], "verified thresholds", flush=True)
