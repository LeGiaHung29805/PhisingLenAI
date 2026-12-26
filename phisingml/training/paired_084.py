"""ROOT 077 vs 083. Paired diagnostics only, never export predictions or IDs."""
import numpy as np

if "CFG" not in globals():
    from .nested_083 import (decisions83, tune83, ROUTES83, _require)

STRATA84 = ("http_root", "http_path", "https_root", "https_path")
FAIL84 = {(47, 1), (147, 4), (247, 4), (247, 5), (347, 4)}


def paired84(y, before, after):
    pos = y == 1
    _require(y.shape == before.shape == after.shape and before.dtype == after.dtype == bool,
             "invalid pairs")
    return dict(n=len(y), positive=int(pos.sum()), negative=int((~pos).sum()),
                tp_saved=int((pos & after & ~before).sum()), tp_lost=int((pos & ~after & before).sum()),
                fp_added=int((~pos & after & ~before).sum()), fp_fixed=int((~pos & ~after & before).sum()),
                fp_common=int((~pos & after & before).sum()), tp_common=int((pos & after & before).sum()))


def shift84(tune, held):
    """Decompose the difference in negative error rates without smoothing."""
    def table(block):
        y, d, strata = block
        neg = y == 0
        count = np.bincount(strata[neg], minlength=4)
        hits = np.bincount(strata[neg & d], minlength=4)
        _require(count.sum() > 0 and len(count) == 4, "invalid strata")
        return count, hits, count/count.sum(), hits/np.maximum(count, 1)
    a, b, u, r = table(tune)
    c, d, v, q = table(held)
    ref = np.where(a > 0, r, q)
    mix = (v-u)*ref
    within = v*(q-ref)
    change = d.sum()/c.sum() - b.sum()/a.sum()
    _require(abs((mix+within).sum()-change) < 1e-12, "FPR decomposition mismatch")
    return [dict(stratum=label, tune_neg=a[i], tune_fp=b[i], held_neg=c[i], held_fp=d[i],
                 supported=int(a[i] > 0 and c[i] > 0), mix_pp=100*mix[i], within_pp=100*within[i],
                 tune_rate=r[i] if a[i] else None, held_rate=q[i] if c[i] else None)
            for i, label in enumerate(STRATA84)]


def concentration84(y, g, pred):
    neg = y == 0
    keys, inv = np.unique(g[neg], return_inverse=True)
    n = np.bincount(inv)
    hits = np.bincount(inv[pred[neg]], minlength=len(keys))
    # Worst case for persistence: maximize removed FP, minimize removed denominator on ties.
    top = np.lexsort((n, -hits))[0]
    rest = n.sum()-n[top]
    _require(rest > 0, "single negative group")
    cap = (int(n.sum())-1)//50
    return dict(neg_groups=len(n), fp_groups=int((hits > 0).sum()), top_fp=hits[top],
                top_neg=n[top], top5_fp=np.sort(hits)[-5:].sum(), cap2=cap,
                excess=max(0, int(hits.sum())-cap), without_top=(hits.sum()-hits[top])/rest,
                still_over=int(50*(hits.sum()-hits[top]) >= rest))


def draws84(g, rng, n):
    unique, inv = np.unique(g, return_inverse=True)
    for _ in range(n):
        picks = rng.integers(len(unique), size=len(unique))
        yield np.repeat(np.arange(len(g)), np.bincount(picks, minlength=len(unique))[inv])


def sensitivity84(seed, fold, tune, held, reps=1000):
    """Threshold resampling never sees held labels. No simulated cut is saved."""
    ty, tg, tf, ts = tune
    hy, hg, hf, hs, locked = held
    t_rng, h_rng = [np.random.default_rng(s) for s in np.random.SeedSequence([84, seed, fold]).spawn(2)]
    results = []

    def measure(y, d):
        pos = y == 1
        _require(pos.any() and (~pos).any(), "empty bootstrap class")
        return d[~pos].mean(), d[pos].mean(), int(50*d[~pos].sum() >= (~pos).sum())

    def add(mode, batch):
        data = np.asarray(batch)
        v = dict(mode=mode, reps=len(batch), over=int(data[:, 2].sum()))
        for i, metric in enumerate(("fpr", "recall")):
            sample = data[:, i]
            v[metric+"_sd"] = sample.std(ddof=1)
            for k, z in zip(("lo", "median", "hi"), np.quantile(sample, [.025, .5, .975])):
                v[metric+"_"+k] = z
        results.append(v)

    changes = []
    for ix in draws84(tg, t_rng, reps):
        cuts, _, _ = tune83(ty[ix], tf[ix], {r: v[ix] for r, v in ts.items()})
        changes.append(measure(hy, decisions83(hs, hf, cuts)["W50"]))
    add("tune_groups", changes)
    add("held_groups", [measure(hy[ix], locked[ix]) for ix in draws84(hg, h_rng, reps)])
    return results


def intervals84(y, g, masks, predictions, reps=2000):
    """Each resampled group carries the full history of both predictions across all seeds."""
    groups, inv = np.unique(g, return_inverse=True)
    nseed = len(predictions["W50"][0])
    columns, names = [], []
    for route, (before, after) in predictions.items():
        for tag in ("all", "html", "https_path", "https_root"):
            if (tag == "all" and route == "B3") or (route != "W50" and tag != ("html" if route == "B3" else "all")):
                continue
            for label, metric in ((0, "fpr"), (1, "recall")):
                use = masks[tag] & (y == label)
                names.append((route, tag, metric))
                for w in (np.full(len(y), nseed), before.sum(0), after.sum(0)):
                    columns.append(np.bincount(inv[use], weights=w[use], minlength=len(groups)))
    matrix = np.stack(columns, axis=1)
    rng = np.random.default_rng(84)
    counts = np.zeros((reps, len(names), 3))
    for start in range(0, reps, 50):
        batch = counts[start:start+50]
        weight = np.stack([np.bincount(rng.integers(len(groups), size=len(groups)), minlength=len(groups))
                           for _ in batch])
        batch[:] = (weight @ matrix).reshape(batch.shape)
    _require((counts[:, :, 0] > 0).all(), "empty CI denominator")
    original = matrix.sum(0).reshape(-1, 3)
    result = []
    for i, (route, tag, metric) in enumerate(names):
        den, a, b = counts[:, i].T
        n, old, new = original[i]
        row = dict(route=route, subset=tag, metric=metric, reps=reps, old_pct=100*old/n,
                   new_pct=100*new/n, delta_pp=100*(new-old)/n)
        for key, vector in (("old_pct", a), ("new_pct", b), ("delta_pp", b-a)):
            row[key+"_lo"], row[key+"_hi"] = np.quantile(100*vector/den, [.025, .975])
        result.append(row)
    return result


def counts84(y, d, key):
    _, tp, fp, n = EXPECT84[key]
    _require((len(y), int(d[y == 1].sum()), int(d[y == 0].sum())) == (n, tp, fp),
             "count mismatch "+str(key))


def check_tune84(y, full, scores, cuts, expected):
    replay, _, _ = tune83(y, full, scores)
    decision = decisions83(scores, full, cuts)
    rows = []
    for key in ROUTES83:
        t, tp, fp, n = expected[key]
        valid = full if key == "B3" else np.ones(len(y), bool)
        pos = (y == 1) & valid
        v = decision[key]
        actual = int(v[pos].sum())
        false = int(v[y == 0].sum())
        threshold = np.where(full, t, cuts["B1"])
        gap = threshold[pos]-scores[key][pos]
        near = gap[(gap > 0) & (gap <= 1e-12)]
        diff = abs(t-replay[key])
        row = dict(route=key, original_tp=tp, replay_tp=actual, original_fp=fp, replay_fp=false,
                   cut_gap=diff, just_below=len(near), max_gap=float(near.max(initial=0)))
        if actual != tp or false != fp or diff > 1e-12:
            print("TUNE BOUNDARY", row, flush=True)
        _require(cuts[key] == t and valid.sum() == n and fp == false and diff <= 1e-12 and
                 (tp == actual or (tp-actual == len(near) and replay[key] < t)),
                 "unexpected tune replay drift")
        rows.append(row)
    return rows


def frozen84(seed, k, proof, root_sha, pins, seals):
    rec = pins[f"{seed}-{k}"]
    paths = {tag: verified(f"{seed}-{k}-{tag}.joblib", rec["files"][tag])
             for tag in ("cal1", "cal3", "B3")}
    hashes = dict(B1=root_sha, **hashes83(paths))
    _require(hashes == rec["files"], "model provenance mismatch")
    cuts = {}
    for key in ROUTES83:
        pin = rec["pins"][key]
        entry = seals[pin]
        _require(entry["split"] == proof, "wrong split")
        t = EXPECT84[seed, k, key, "held"][0]
        _require(t == EXPECT84[seed, k, key, "tune"][0], "threshold drift")
        actual = evidence83(key, hashes, t, rec["pins"]["B1"])
        cuts[key] = verify_cut(entry["cut"], proof, pinned_sha=pin, **actual)
    return {key: joblib.load(path) for key, path in paths.items()}, cuts


def transitions84(y, full, s0, s1, c0, c1):
    old = decisions83(s0, full, c0)
    new = decisions83(s1, full, c1)
    scored = decisions83(s1, full, c0)
    recut = decisions83(s0, full, c1)
    for route in ROUTES83:
        use = full if route == "B3" else np.ones(len(y), bool)
        change = np.abs(s0[route][use]-s1[route][use])
        _require(np.isfinite(change).all(), "nonfinite score")
        d0, d1, ds, dc = (v[route][use] for v in (old, new, scored, recut))
        yield route, dict(**paired84(y[use], d0, d1), max_abs=change.max(), mean_abs=change.mean(),
                          score_over_tol=(change > 1e-10).sum(), changed=(d0 != d1).sum(),
                          score_first=(d0 != ds).sum(), cut_second=(ds != d1).sum(),
                          cut_first=(d0 != dc).sum(), score_second=(dc != d1).sum())


def diagnose84(seed, k, blocks, y, g, full, core, s0, s1, st, c0, c1, repeats, out):
    tune, held = blocks[-2:]
    base = dict(seed=seed, fold=k, flagged=int((seed, k) in FAIL84))
    d0 = decisions83(s0, full[held], c0)["W50"]
    d1 = decisions83(s1, full[held], c1)["W50"]
    dt = decisions83(st, full[tune], c1)["W50"]
    fp = (y[held] == 0) & d1
    false = (y[tune] == 0) & dt
    pairs = paired84(y[held], d0, d1)
    _require((50*int(fp.sum()) >= pairs["negative"]) == bool(base["flagged"]), "unexpected FPR")
    cut = np.where(full[held], c1["W50"], c1["B1"])
    margin = s1["W50"]-cut
    change = shift84((y[tune], dt, core[tune]), (y[held], d1, core[held]))
    for i, row in enumerate(change):
        sub = core[held] == i
        out["strata"].append(dict(**base, **row, old_fp=int((sub & d0 & (y[held] == 0)).sum()),
                                  new_only=int((sub & fp & ~d0).sum())))
    # Repeated errors are measured solely from the already sealed decisions.
    support = concentration84(y[held], g[held], d1)
    tr = (y[tune], g[tune], full[tune], st)
    te = (y[held], g[held], full[held], s1, d1)
    sim = sensitivity84(seed, k, tr, te)
    out["sensitivity"].extend(dict(**base, **item) for item in sim)
    for route in ("B1", "B3", "W50"):
        for j, part, scores, cuts in ((tune, "tune", st, c1), (held, "held", s1, c1)):
            neg = y[j] == 0
            if route == "B3":
                neg &= full[j]
            p = scores[route][neg]
            out["tail"].append(dict(**base, part=part, route=route, n=len(p), operating=cuts[route],
                                    p95=np.quantile(p, .95), p98=np.quantile(p, .98),
                                    p985=np.quantile(p, .985), p99=np.quantile(p, .99)))
    record = dict(**base, **pairs, **support, old_cut=c0["W50"], new_cut=c1["W50"],
                  tune_neg=int((y[tune] == 0).sum()), tune_fp=int(false.sum()),
                  tune_fpr=false.sum()/(y[tune] == 0).sum(), held_fp=int(fp.sum()),
                  held_fpr=fp.sum()/pairs["negative"], old_fpr=(pairs["fp_common"]+pairs["fp_fixed"])/pairs["negative"],
                  near_fp=int((fp & (margin <= .05)).sum()), fallback_fp=int((fp & ~full[held]).sum()),
                  repeated_fp=int((fp & (repeats[held] == 5)).sum()),
                  unique_seed_fp=int((fp & (repeats[held] == 1)).sum()),
                  mix_pp=sum(z["mix_pp"] for z in change), within_pp=sum(z["within_pp"] for z in change),
                  tune_sd_pp=100*sim[0]["fpr_sd"], held_sd_pp=100*sim[1]["fpr_sd"],
                  tune_over=sim[0]["over"], held_over=sim[1]["over"])
    out["diagnosis"].append(record)
    print("FPR", seed, k, record["tune_fpr"], record["held_fpr"], "excess", record["excess"],
          "resampled over", sim[0]["over"], sim[1]["over"], flush=True)


def rollup84(y, g, masks, pred, out):
    for route, (a, b) in pred.items():
        for label, selected in (("tp_saved", (y == 1) & b & ~a), ("tp_lost", (y == 1) & a & ~b),
                                ("fp_added", (y == 0) & b & ~a), ("fp_fixed", (y == 0) & a & ~b),
                                ("fp_077", (y == 0) & a), ("fp_083", (y == 0) & b)):
            freq = selected.sum(0)
            out["unique"].append(dict(route=route, event=label, occurrences=int(freq.sum()),
                                      rows=int((freq > 0).sum()), groups=len(np.unique(g[freq > 0])),
                                      **{f"times_{i}": int((freq == i).sum()) for i in range(1, 6)}))
    out["intervals"] = intervals84(y, g, masks, pred)


def run84():
    start = time.monotonic()
    _require(__debug__ and sklearn.__version__ == CFG["sklearn"] and
             catboost.__version__ == CFG["catboost"], "unexpected runtime")
    cfg = dict(spec="26f2f12", code=COMMIT84, code083=CODE83, revision=LOCK["revision"],
               split_hash=CFG["pilot_split"], seeds=SEEDS[1:], fits=0, epochs=None,
               files=FILES84, device="CPU", sklearn=sklearn.__version__, catboost=catboost.__version__,
               numpy=np.__version__, ci_reps=2000, diagnostic_reps=1000)
    print("CONFIG", json.dumps(cfg), flush=True)
    paths = {name: verified(name, value) for name, value in FILES84.items()}
    out = {name: [] for name in ("splits", "changes", "metrics", "paired", "diagnosis",
                                 "strata", "sensitivity", "tail", "unique", "boundary")}
    y, orig, full, text, a, x = inputs()
    keys = np.load(verified("intl-keys.npz", PILOT["intl-keys.npz"]), allow_pickle=False)
    ids = [CFG["pilot_split"]+"/"+str(i) for i in np.flatnonzero(keys["splits"] == "train")]
    bridge = np.load(verified("groups070.npy", BRIDGE["sha256"]), allow_pickle=False)
    g, splits = preflight83(y, orig, full, x, bridge, ids, out)
    old_name, root77, models = joblib.load(paths["ROOT077.joblib"])
    old1 = {(s, k): (lr, cuts) for s, k, lr, cuts in models}
    old3 = {(s, k): (cuts, tree, platt) for s, k, arm, cuts, _, tree, platt in
            joblib.load(paths["folds075.joblib"]) if arm == "pilot"}
    _require(old_name == "ROOT" and set(splits) == set(old1) == set(old3), "wrong old models")
    root83 = joblib.load(paths["root083.joblib"])
    seals = json.loads(paths["cuts.json"].read_bytes())
    pins = {entry["name"]: entry for entry in map(json.loads, paths["pins.jsonl"].read_text().splitlines())}
    _require(len(seals) == 75 and len(pins) == 25, "incorrect seal count")
    bank = np.load(paths["paired083.npz"], allow_pickle=False)
    prior_raw = margins(root77, text, a)
    core = cells(a)[0].astype(int)
    masks = dict(all=np.ones(len(y), bool), html=full, missing=~full)
    masks.update({name: full & (core == i) for i, name in enumerate(STRATA84)})
    pred = {r: np.zeros((2, 5, len(y)), bool) for r in ROUTES83}
    repeats = sum(bank[f"d_{s}_W50"].astype(int) for s in SEEDS[1:])
    print("READY", len(ids), len(np.unique(g)), len(splits), flush=True)
    for j, seed in enumerate(SEEDS[1:]):
        values = {r: np.full((2, len(y)), np.nan) for r in ROUTES83}
        for k in range(1, 6):
            blocks = splits[seed, k]
            tune, held = blocks[-2:]
            proof = proof83(ids, g, seed, k, blocks)
            current, c1 = frozen84(seed, k, proof, cfg["files"]["root083.joblib"], pins, seals)
            lr, c0 = old1[seed, k]
            prior_cuts, tree, platt = old3[seed, k]
            historical = {"cal1": lr, "B3": tree, "cal3": platt}
            for r in ROUTES83:
                _require(c0[r] == prior_cuts[r] == EXPECT84[seed, k, r, "077"][0], "historical cut")
            raw = lambda ix: margins(root83, text[ix], a[ix])
            st = scores83(tune, raw, current, x, full)
            h = scores83(held, raw, current, x, full)
            s0 = scores83(held, lambda ix: prior_raw[ix], historical, x, full)
            s1 = {r: bank[f"p_{seed}_{r}"][held] for r in ROUTES83}
            d0 = decisions83(s0, full[held], c0)
            d1 = decisions83(s1, full[held], c1)
            replay = decisions83(h, full[held], c1)
            refs = {r: EXPECT84[seed, k, r, "tune"] for r in ROUTES83}
            for item in check_tune84(y[tune], full[tune], st, c1, refs):
                out["boundary"].append(dict(seed=seed, fold=k, **item))
            for route, row in transitions84(y[held], full[held], s0, s1, c0, c1):
                mask = full[held] if route == "B3" else np.ones(len(held), bool)
                counts84(y[held][mask], d0[route][mask], (seed, k, route, "077"))
                counts84(y[held][mask], d1[route][mask], (seed, k, route, "held"))
                delta = np.max(np.abs(s1[route][mask]-h[route][mask]))
                _require(delta <= 1e-10 and np.array_equal(replay[route], d1[route])
                         and np.array_equal(d1[route], bank[f"d_{seed}_{route}"][held]), "held replay")
                for v, (p, d) in enumerate(((s0, d0), (s1, d1))):
                    pred[route][v, j, held] = d[route]
                    values[route][v, held] = p[route]
                out["changes"].append(dict(seed=seed, fold=k, route=route, replay_abs=delta, **row))
            diagnose84(seed, k, blocks, y, g, full, core, s0, s1, st, c0, c1, repeats, out)
        for r in ROUTES83:
            for subset, use in masks.items():
                if r == "B3" and subset in ("all", "missing"):
                    continue
                base = dict(seed=seed, route=r, subset=subset)
                pair = paired84(y[use], pred[r][0, j, use], pred[r][1, j, use])
                out["paired"].append(dict(**base, **pair))
                for v, version in enumerate(("077", "083")):
                    stats = stats83(y[use], values[r][v, use], pred[r][v, j, use])
                    out["metrics"].append(dict(**base, version=version, **stats))
        print("PAIRED", seed, paired84(y, pred["W50"][0, j], pred["W50"][1, j]), flush=True)
    rollup84(y, g, masks, pred, out)
    for name, rows in out.items():
        pd.DataFrame(rows).to_csv(name+".csv", index=False)
    cfg.update(seconds=time.monotonic()-start, paired_rows=len(y)*5, verified_pins=len(seals))
    Path("config084.json").write_text(json.dumps(cfg, indent=2))
    print("DONE", cfg["seconds"], cfg["paired_rows"], flush=True)
