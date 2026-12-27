"""Read-only held diagnostics. No test or external samples, training or threshold search."""
import numpy as np

if "CFG" not in globals():
    from sklearn.metrics import roc_auc_score
    from .paired_084 import paired84
    from .leakage_guard import _require
    from .nested_083 import ROUTES83

KINDS85 = ("http_root", "http_path", "https_root", "https_path")
SHAPE85 = (0, 3, 4, 5, 7, 10, 11, 12, 13, 15, 16, 17)
REPS85 = 5
BAD85 = {(47, 1), (147, 4), (247, 4), (247, 5), (347, 4)}


def donor85(cells, groups, rng):
    """Uniformly draw another row in the same cell, excluding the entire own group."""
    donor = np.arange(len(cells))
    for code in np.unique(cells):
        ix = np.flatnonzero(cells == code)
        order = ix[np.argsort(groups[ix], kind="stable")]
        keys = groups[order]
        lo = np.searchsorted(keys, keys)
        hi = np.searchsorted(keys, keys, side="right")
        available = len(keys)-(hi-lo)
        if not available.any():
            continue
        pick = rng.integers(available)
        donor[order] = order[pick + (pick >= lo)*(hi-lo)]
    changed = donor != np.arange(len(cells))
    _require(np.all(cells[donor] == cells) and
             np.all(groups[donor[changed]] != groups[changed]), "bad donor")
    return donor, changed


def matched85(y, score, strata):
    comparable, credit, used = 0, 0., 0
    for code in np.unique(strata):
        m = strata == code
        count = int(y[m].sum()) * int((y[m] == 0).sum())
        if count:
            comparable += count
            credit += count * roc_auc_score(y[m], score[m])
            used += int(m.sum())
    all_pairs = int(y.sum()) * int((y == 0).sum())
    return dict(pairs=comparable, possible=all_pairs, covered_rows=used,
                auc_matched=credit/comparable if comparable else None,
                pair_coverage=comparable/all_pairs if all_pairs else None)


def collision85(y, ids):
    _, code = np.unique(ids, return_inverse=True)
    n = np.bincount(code)
    p = np.bincount(code, weights=y)
    mixed = (p > 0) & (p < n)
    return dict(n=len(y), unique=len(n), mixed=int(mixed.sum()),
                mixed_rows=int(n[mixed].sum()), min_errors=int(np.minimum(p, n-p).sum()))


def coverage85(y, g):
    pos = y == 1
    pg, ng = len(np.unique(g[pos])), len(np.unique(g[~pos]))
    return dict(groups=len(np.unique(g)), pos_groups=pg, neg_groups=ng,
                minority_lt20=min(pg, ng) < 20, positive_rate=pos.mean() if len(y) else None)


def boot85(y, g, votes, reps=2000):
    """Compress identical group count tuples, preserving repeated predictions of each group."""
    _, ix = np.unique(g, return_inverse=True)
    _require(votes.shape == (5, len(y)), "expected five held predictions")
    d = votes.sum(axis=0)
    table = np.stack([np.bincount(ix, weights=v) for v in (5*y, 5*(1-y), d*y, d*(1-y))], axis=1)
    kinds, counts = np.unique(table, axis=0, return_counts=True)
    sampled = np.random.default_rng(85).multinomial(len(table), counts/len(table), size=reps) @ kinds
    result = {}
    for i, key in enumerate(("recall", "fpr")):
        ok = sampled[:, i] > 0
        result[key+"_draws"] = int(ok.sum())
        if ok.any():
            result[key+"_lo"], result[key+"_hi"] = np.quantile(
                sampled[ok, i+2] / sampled[ok, i], [.025, .975])
    return result


def masks85(core, cell, full, axes):
    late, other, unknown = axes.T
    cuts = {"early": ~late, "late": late, "en": ~(other | unknown),
            "non_en": other, "unknown": unknown}
    masks = dict(all=np.ones(len(core), bool), html=full, missing=~full,
                 http=full & (core < 2), https=full & (core >= 2),
                 query=full & (cell % 4 >= 2), no_query=full & (cell % 4 < 2))
    for i, kind in enumerate(KINDS85):
        masks[kind] = full & (core == i)
    for name, m in cuts.items():
        masks[name] = full & m
        for key in KINDS85[2:]:
            masks[key+"_"+name] = masks[key] & m
    for i in range(16):
        masks[f"cell_{i:02}"] = full & (cell == i)
    return masks


def profile85(out, y, g, masks, scores, votes, cells):
    for subset, mask in masks.items():
        out["coverage"].append(dict(subset=subset, n=int(mask.sum()), positive=int(y[mask].sum()),
                                    negative=int((y[mask] == 0).sum()), **coverage85(y[mask], g[mask])))
        if not mask.any():
            continue
        for key in ROUTES83:
            if key == "B3" and subset in ("all", "missing"):
                continue
            code = dict(route=key, subset=subset)
            v = votes[key][:, mask]
            for j, seed in enumerate(SEEDS[1:]):
                s = scores[key][j, mask]
                out["metrics"].append(dict(**code, seed=seed, **stats83(y[mask], s, v[j])))
                if subset in ("html", "https_root", "https_path"):
                    out["matched"].append(dict(**code, seed=seed, **matched85(y[mask], s, cells[mask])))
            if subset in ("all", "html", "http", "https", *KINDS85, "cell_08", "cell_09"):
                out["intervals"].append(dict(**code, **boot85(y[mask], g[mask], v)))
        if subset not in ("all", "missing"):
            for j, seed in enumerate(SEEDS[1:]):
                b1, b3, w = [votes[k][j, mask] for k in ROUTES83]
                for label, left, right in (("B1_B3", b1, b3), ("B1_W50", b1, w)):
                    out["paired"].append(dict(seed=seed, subset=subset, pair=label,
                                               **paired84(y[mask], left, right)))


def stress85(seed, k, ix, y, group, full, text, a, x, core, cell, bundle, models, cuts, scores, out):
    """Only copy input columns. No mutation of scores, fitted parameters or original examples."""
    h = ix[full[ix]]
    labels, groups, digits = y[h], group[h], cell[h]
    num, html = a[h], x[h]
    p, q = scores["B1"][full[ix]], scores["B3"][full[ix]]
    _require(np.array_equal(num[:, [4, 6, 21]], html[:, [4, 6, 21]]), "inconsistent URL fields")
    baseline = {"B1": p, "B3": q, "W50": (p+q)/2}
    subsets = {"html": np.ones(len(h), bool)}
    subsets.update({name: core[h] == i for i, name in enumerate(KINDS85)})
    for i in (8, 9, 12, 13):
        subsets[f"cell_{i:02}"] = digits == i

    def record(mode, rep, key, value, eligible):
        orig = baseline[key]
        _require(np.isfinite(value).all(), "invalid probe score")
        old, new = orig >= cuts[key], value >= cuts[key]
        for name, m in subsets.items():
            change = paired84(labels[m], old[m], new[m])
            out["probe"].append(dict(seed=seed, fold=k, mode=mode, rep=rep, route=key, subset=name,
                                     eligible=int((eligible & m).sum()), changed=int((m & (new != old)).sum()),
                                     delta_sum=float((value-orig)[m].sum()),
                                     abs_sum=float(np.abs(value-orig)[m].sum()), **change))

    def score(mode, rep, u, z, eligible):
        alt_q = models["cal3"].predict_proba(logits83(models["B3"], z))[:, 1]
        record(mode, rep, "B3", alt_q, eligible)
        if u is not None:
            alt_p = models["cal1"].predict_proba(margins(bundle, text[h], u))[:, 1]
            record(mode, rep, "B1", alt_p, eligible)
            record(mode+"_b1_only", rep, "W50", (alt_p+q)/2, eligible)
            record(mode+"_b3_only", rep, "W50", (p+alt_q)/2, eligible)
        else:
            alt_p = p
        record(mode, rep, "W50", (alt_p+alt_q)/2, eligible)

    for tag, col in (("https", 21), ("subdomain", 6)):
        u, z = num.copy(), html.copy()
        u[:, col] = z[:, col] = (num[:, col] == 0)
        score(tag, 0, u, z, subsets["html"])
    for rep in range(REPS85):
        rng = np.random.default_rng([85, seed, k, rep])
        partner, ok = donor85(digits & ~4, groups, rng)
        u, z = num.copy(), html.copy()
        u[:, SHAPE85] = num[partner][:, SHAPE85]
        z[:, SHAPE85] = html[partner][:, SHAPE85]
        score("shape", rep, u, z, ok)
        partner, ok = donor85(digits, groups, rng)
        z = html.copy()
        z[:, 28:] = html[partner, 28:]
        score("html34", rep, None, z, ok)


def errors85(y, g, masks, votes, scores, limits, out):
    b1, b3, w = (votes[r] for r in ROUTES83)
    for label, title in ((0, "FP"), (1, "FN")):
        wrong = w != label
        stable = wrong.all(0)
        joint = ((b1 != label) & (b3 != label)).all(0)
        far = (np.abs(scores["W50"]-limits) > .10).all(0)
        for subset, m in masks.items():
            if subset in ("all", "missing") or not m.any():
                continue
            use = m & (y == label)
            ever = use & wrong.any(0)
            same = use & stable
            out["persistent"].append(dict(subset=subset, error=title, n=int(use.sum()),
                occurrences=int(wrong[:, use].sum()), ever=int(ever.sum()),
                sometimes=int((ever & ~stable).sum()), always=int(same.sum()),
                groups_always=len(np.unique(g[same])), both_always=int((same & joint).sum()),
                far_always=int((same & far).sum()), far_joint=int((same & joint & far).sum())))


def representations85(y, full, text, a, x, bundle):
    keep, tf = bundle[:2]
    matrix = tf.transform(text[full][:, keep]).tocsr()
    matrix.eliminate_zeros()
    matrix.sort_indices()
    ids = list(fingerprints(matrix, a[full]))
    together = [hashlib.sha256(bytes.fromhex(tag)+row.tobytes()).hexdigest()
                for tag, row in zip(ids, x[full], strict=True)]
    keys = {"url28": [row.tobytes().hex() for row in a[full]],
            "b3_62": [row.tobytes().hex() for row in x[full]],
            "b1_with_text": ids, "combined": together}
    return [dict(representation=name, **collision85(y[full], values)) for name, values in keys.items()]


def run85():
    start = time.monotonic()
    _require(__debug__ and sklearn.__version__ == CFG["sklearn"] and
             catboost.__version__ == CFG["catboost"], "unexpected runtime")
    cfg = dict(spec="711a62e", code=COMMIT85, source=COMMIT83, revision=LOCK["revision"],
               split_hash=CFG["pilot_split"], files=FILES85, device="CPU", fits=0, epochs=None,
               sklearn=sklearn.__version__, catboost=catboost.__version__, numpy=np.__version__,
               seeds=SEEDS[1:], donated_repeats=REPS85, shape_columns=SHAPE85, ci_reps=2000)
    print("CONFIG", json.dumps(cfg), flush=True)
    paths = {name: verified(name, sha) for name, sha in FILES85.items()}
    y, orig, full, text, a, x = inputs()
    keys = np.load(verified("intl-keys.npz", PILOT["intl-keys.npz"]), allow_pickle=False)
    ids = [CFG["pilot_split"]+"/"+str(i) for i in np.flatnonzero(keys["splits"] == "train")]
    bridge = np.load(verified("groups070.npy", BRIDGE["sha256"]), allow_pickle=False)
    axes = np.load(paths["axes066.npy"], allow_pickle=False)
    _require(axes.shape == (len(y), 3) and axes.dtype == bool and
             axes.sum(0).tolist() == AXES85["counts"] and AXES85["signature"] == PARTITIONS["signature"],
             "axis mismatch")
    out = {name: [] for name in ("splits", "support", "replay", "metrics", "coverage", "paired",
                                 "matched", "intervals", "probe", "persistent")}
    groups, splits = preflight83(y, orig, full, x, bridge, ids, out)
    bundle = joblib.load(paths["root083.joblib"])
    seals = json.loads(paths["cuts.json"].read_bytes())
    pins = {e["name"]: e for e in map(json.loads, paths["pins.jsonl"].read_text().splitlines())}
    _require(len(seals) == 75 and len(pins) == 25, "missing provenance")
    bank = np.load(paths["paired083.npz"], allow_pickle=False)
    core, cell = [arr.astype(int) for arr in cells(a)]
    _require(np.array_equal(core, cell//4) and set(core) == set(range(4)), "strata")
    masks = masks85(core, cell, full, axes)
    scores = {r: np.stack([bank[f"p_{s}_{r}"] for s in SEEDS[1:]]) for r in ROUTES83}
    votes = {r: np.stack([bank[f"d_{s}_{r}"] for s in SEEDS[1:]]) for r in ROUTES83}
    limits = np.full((5, len(y)), np.nan)
    print("READY", len(y), len(np.unique(groups)), len(splits), flush=True)
    for j, seed in enumerate(SEEDS[1:]):
        for k in range(1, 6):
            blocks = splits[seed, k]
            proof = proof83(ids, groups, seed, k, blocks)
            models, cuts = frozen84(seed, k, proof, FILES85["root083.joblib"], pins, seals)
            h = blocks[-1]
            raw = lambda ix: margins(bundle, text[ix], a[ix])
            replay = scores83(h, raw, models, x, full)
            pred = decisions83(replay, full[h], cuts)
            saved = {r: scores[r][j, h] for r in ROUTES83}
            limits[j, h] = np.where(full[h], cuts["W50"], cuts["B1"])
            for route in ROUTES83:
                valid = full[h] if route == "B3" else np.ones(len(h), bool)
                delta = np.max(np.abs(saved[route][valid]-replay[route][valid]))
                _require(delta <= 1e-10 and np.array_equal(pred[route], votes[route][j, h]),
                         "held drift")
                d, yy = pred[route][valid], y[h][valid]
                counts84(yy, d, (seed, k, route, "held"))
                if route == "W50":
                    _require((50*int(d[yy == 0].sum()) >= int((yy == 0).sum())) ==
                             ((seed, k) in BAD85), "flagged folds changed")
                out["replay"].append(dict(seed=seed, fold=k, route=route, n=len(d),
                    tp=int(d[yy == 1].sum()), fp=int(d[yy == 0].sum()), max_abs=delta,
                    pin=pins[f"{seed}-{k}"]["pins"][route]))
            for role, ix in zip(ROLES, blocks, strict=True):
                for c in range(16):
                    use = ix[full[ix] & (cell[ix] == c)]
                    out["support"].append(dict(seed=seed, fold=k, flagged=int((seed, k) in BAD85),
                        role=role, cell=c, n=len(use), positive=int(y[use].sum()),
                        negative=int((y[use] == 0).sum()), **coverage85(y[use], groups[use])))
            stress85(seed, k, h, y, groups, full, text, a, x, core, cell, bundle, models, cuts, saved, out)
            print("CHECKED", seed, k, "held", len(h), "seconds", round(time.monotonic()-start, 2), flush=True)
    _require(np.isfinite(limits).all(), "incomplete held roster")
    profile85(out, y, groups, masks, scores, votes, cell)
    errors85(y, groups, masks, votes, scores, limits, out)
    out["conflicts"] = representations85(y, full, text, a, x, bundle)
    for name, rows in out.items():
        pd.DataFrame(rows).to_csv(name+".csv", index=False)
    cfg.update(seconds=time.monotonic()-start, pins=len(out["replay"]), held_rows=5*len(y))
    Path("config085.json").write_text(json.dumps(cfg, indent=2))
    print("DONE", cfg["seconds"], cfg["pins"], "pins", cfg["held_rows"], "held", flush=True)
