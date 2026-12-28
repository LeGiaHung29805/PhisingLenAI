"""Pre-registered 094 comparisons on development data, packaged by stage_094."""

from collections import Counter, defaultdict
from pathlib import Path
import json
import time

import numpy as np

if "RUN94" not in globals():
    from .audit_081 import cross81
    from .leakage_guard import ROLES, check_split
    from .temporal_093 import membership93

MASKS94 = {"FREE": 0, "SCHEME": 2, "PATH": 1, "BOTH": 3}
ARM94 = ["OOO"] + [k + str(i) for i in range(1, 4) for k in MASKS94]
PAIRS94 = (
    [(k, "OOO") for k in MASKS94]
    + [(k, "FREE") for k in ("SCHEME", "PATH", "BOTH")]
    + [("BOTH", "SCHEME"), ("BOTH", "PATH")]
)
CELLS94 = ("http_root", "http_path", "https_root", "https_path")


def units94(ix, g, y, core):
    # Only supplied indices are allowed to contribute to matching.
    by_group = defaultdict(list)
    for j in ix:
        by_group[int(g[j])].append(int(j))
    result = []
    for members in by_group.values():
        signature = tuple(sorted(4 * int(y[j]) + int(core[j]) for j in members))
        assert signature[0] >= 0 and signature[-1] < 8
        result.append((signature, members))
    return result


def project94(signature, mask):
    return tuple(sorted(v & (4 | mask) for v in signature))


def match94(early, available, held, g, y, core, seed, k, repeat):
    """Fix slots using the strictest feasible match, then vary donor requirements only."""
    learn, cal, tune = early
    assert cross81(g, [learn, cal, tune, available, held]) == 0
    assert all(len(ix) == len(set(ix)) for ix in [learn, cal, tune, available, held])
    rng = np.random.default_rng([94, seed, k, repeat])
    old = units94(learn, g, y, core)
    donors = units94(available, g, y, core)
    rng.shuffle(old)
    rng.shuffle(donors)
    amounts = Counter(sig for sig, _ in old)
    offers = Counter(sig for sig, _ in donors)
    left = {sig: min(n // 4, offers[sig]) for sig, n in amounts.items()}
    capacity = sum(n // 4 for n in amounts.values())
    slots = []
    for sig, group in old:
        if left[sig]:
            slots.append((sig, group))
            left[sig] -= 1
    if not slots:
        raise ValueError("no matched groups")
    pos = {j: i for i, j in enumerate(learn)}
    removed = np.array(sorted(j for _, unit in slots for j in unit))
    where = np.array([pos[j] for j in removed])
    keep = np.setdiff1d(learn, removed)
    plans = {}
    for name, mask in MASKS94.items():
        bank = defaultdict(list)
        for sig, u in reversed(donors):
            bank[project94(sig, mask)].append(u)
        replaced = learn.copy()

        def code(j):
            return (int(y[j]), int(core[j]) & mask)

        for signature, group in slots:
            take = bank[project94(signature, mask)].pop()
            for a, b in zip(sorted(group, key=code), sorted(take, key=code), strict=True):
                assert code(a) == code(b)
                replaced[pos[a]] = b
        chosen = replaced[where]
        assert np.array_equal(np.sort(np.flatnonzero(learn != replaced)), np.sort(where))
        assert len(set(g[chosen])) == len(slots) and len(set(chosen)) == len(removed)
        assert np.array_equal(y[learn], y[replaced])
        assert np.array_equal(core[learn] & mask, core[replaced] & mask)
        assert not np.intersect1d(g[keep], g[removed]).size
        assert cross81(g, [replaced, cal, tune, held]) == 0
        expected = np.concatenate((keep, chosen, cal, tune, held))
        meta = dict(
            capacity=capacity,
            matched_groups=len(slots),
            missing=capacity - len(slots),
            swapped=len(where),
            slots_sha=membership93(removed),
            donor_sha=membership93(np.sort(chosen)),
        )
        for tag, ix in [("old", removed), ("new", chosen)]:
            counts = np.bincount(4 * y[ix] + core[ix], minlength=8)
            meta.update({f"{tag}_{i}": int(n) for i, n in enumerate(counts)})
        plans[name + str(repeat)] = ((replaced, cal, tune, held), expected, meta)
    return plans


def proof94(blocks, expected, ids, g, revision, seed, k):
    roles = {role: [(ids[j], str(g[j])) for j in ix] for role, ix in zip(ROLES, blocks, strict=True)}
    return check_split(
        roles,
        revision=revision,
        grouping="bridge-time-url-094",
        seed=seed,
        fold=k,
        expected_ids=[ids[j] for j in expected],
    )


def preflight94(full, g, late, ids):
    result = {}
    for seed in SEEDS[1:]:
        roles, used = forward91(g, full, late, seed)
        assert len(used) == 9931 and _digest(proof93(ids, g, roles, seed, 1, reference=True)) == PRIOR91[seed]
        target = roles[-1]
        splitter = GroupKFold(5, shuffle=True, random_state=seed)
        seen = np.zeros(len(g), int)
        for k, (other, part) in enumerate(splitter.split(target, groups=g[target]), 1):
            held, available = target[part], target[other]
            blocks = (*roles[:3], held)
            expected = np.setdiff1d(used, available)
            assert cross81(g, [*blocks, available]) == 0
            assert _digest(proof93(ids, g, blocks, seed, k)) == OLD93[seed, k][0]
            assert [membership93(ix) for ix in blocks] == OLD93[seed, k][1]
            proof94(blocks, expected, ids, g, INFO["revision"], seed, k)
            result[seed, k] = blocks, available, expected
            seen[held] += 1
        assert np.array_equal(seen, (full & late).astype(int))
    print("094 SPLITS VERIFIED", len(result), flush=True)
    return result


def fold94(seed, k, setup, inputs, root, root_file, root_hash, out, seals, acc):
    x, y, g, core, late, text, a, ids = inputs
    blocks, available, expected = setup
    learn, cal, tune, held = blocks
    plans = {"OOO": (blocks, expected, None)}
    for rep in (1, 2, 3):
        plans.update(match94(blocks[:3], available, held, g, y, core, seed, k, rep))
    assert list(plans) == ARM94
    proofs = {}
    for arm, (parts, population, meta) in plans.items():
        proofs[arm] = proof94(parts, population, ids, g, INFO["revision"], seed, k)
        idx = parts[0]
        assert np.array_equal(late[idx], idx != learn)
        for role, ix in zip(ROLES, parts, strict=True):
            out["roles"].append(
                dict(
                    seed=seed,
                    fold=k,
                    arm=arm,
                    role=role,
                    order_sha=membership93(ix),
                    groups=len(np.unique(g[ix])),
                    **proofs[arm]["roles"][role],
                )
            )
        if meta is not None:
            out["matches"].append(dict(seed=seed, fold=k, arm=arm, **meta))
    for ix in (learn, cal, tune):
        limit83(y[ix])

    def raw(ix):
        return margins(root, text[ix], a[ix])

    assert digest(root_file) == root_hash
    url = dict(candidates())["interaction"].fit(raw(cal), y[cal])
    url_file = Path("interaction.joblib")
    url, url_hash = persist93(url_file, url)
    assert int(url[-1].n_iter_[0]) < 2000
    p = url.predict_proba(raw(tune))[:, 1]
    jobs = {}
    for arm, (parts, _, _) in plans.items():
        tr = parts[0]
        start = time.monotonic()
        tree = catboost.CatBoostClassifier(**CB).fit(x[tr], y[tr])
        loss = tree.get_evals_result()["learn"]["Logloss"]
        assert len(loss) == tree.tree_count_ == 180 and np.isfinite(loss).all()
        tree_file = Path(arm + ".joblib")
        tree, tree_hash = persist93(tree_file, tree)
        pl = LogisticRegression(C=10000, **LR).fit(logits83(tree, x[cal]), y[cal])
        assert pl.n_iter_[0] < 2000 and pl.coef_[0, 0] > 0
        pl_file = Path(arm + "-platt.joblib")
        pl, pl_hash = persist93(pl_file, pl)
        for i, v in enumerate(loss, 1):
            out["loss"].append(dict(seed=seed, fold=k, arm=arm, iteration=i, loss=v))
        hist = dict(
            seed=seed,
            fold=k,
            arm=arm,
            learn=len(tr),
            positive=int(y[tr].sum()),
            cal=len(cal),
            b1_cal=int(url[-1].n_iter_[0]),
            b3_cal=int(pl.n_iter_[0]),
            iterations=len(loss),
            seconds=time.monotonic() - start,
            **{"loss_" + str(i): loss[i - 1] for i in (1, 60, 120, 180)},
        )
        print("FIT", hist, flush=True)
        out["history"].append(hist)
        scores = routes83(p, pl.predict_proba(logits83(tree, x[tune]))[:, 1], np.ones(len(tune), bool))
        cuts, caps, missing = tune83(y[tune], np.ones(len(tune), bool), scores)
        assert missing == 0
        hashes = dict(B1=root_hash, cal1=url_hash, B3=tree_hash, cal3=pl_hash)
        pins = {}
        for route in ROUTES83:
            args = evidence83(route, hashes, cuts[route], pins.get("B1"))
            args["route"] = route + "-" + arm
            rec = bind_cut(proofs[arm], **args)
            pin = pin_cut(rec)
            assert pin not in seals
            seals[pin] = dict(split=proofs[arm], cut=rec)
            pins[route] = pin
        with Path("pins.jsonl").open("a") as dst:
            print(json.dumps(dict(seed=seed, fold=k, arm=arm, pins=pins, hashes=hashes)), file=dst)
        jobs[arm] = tree, pl, tree_file, pl_file, cuts, caps, pins, scores
    ledger = Path("cuts.json")
    ledger.write_text(json.dumps(seals, sort_keys=True, allow_nan=False))
    saved = json.loads(ledger.read_bytes())
    print("LOCK BEFORE HELD", seed, k, _digest([j[6] for j in jobs.values()]), flush=True)
    real = dict(B1=digest(root_file), cal1=digest(url_file))
    verified_rows = {}
    for arm, (_, _, tf, pf, cuts, _, pins, _) in jobs.items():
        proof = proof94(*plans[arm][:2], ids, g, INFO["revision"], seed, k)
        hashes = dict(**real, B3=digest(tf), cal3=digest(pf))
        for route, pin in pins.items():
            args = evidence83(route, hashes, cuts[route], pins.get("B1"))
            args["route"] = route + "-" + arm
            assert proof == saved[pin]["split"]
            verify_cut(saved[pin]["cut"], proof, pinned_sha=pin, **args)
            verified_rows[arm, route] = dict(cut_sha256=pin, split_sha256=_digest(proof), **args)
    ph = url.predict_proba(raw(held))[:, 1]
    for arm, (tree, pl, tf, pf, cuts, caps, pins, st) in jobs.items():
        sh = routes83(ph, pl.predict_proba(logits83(tree, x[held]))[:, 1], np.ones(len(held), bool))
        for part, ix, scores in (("tune", tune, st), ("held", held, sh)):
            for route, z in scores.items():
                flags = z >= cuts[route]
                stats = stats83(y[ix], z, flags)
                out["folds"].append(
                    dict(
                        seed=seed,
                        fold=k,
                        arm=arm,
                        part=part,
                        model=route,
                        tune_cap=caps[route],
                        **verified_rows[arm, route],
                        **stats,
                    )
                )
                if part == "tune":
                    assert stats["fp"] <= caps[route]
                else:
                    score, pred = acc[arm, route]
                    assert np.isnan(score[ix]).all()
                    score[ix], pred[ix] = z, flags
        tf.unlink()
        pf.unlink()
    url_file.unlink()


def run94():
    start = time.monotonic()
    assert __debug__ and not Path("pins.jsonl").exists()
    assert (sklearn.__version__, catboost.__version__, np.__version__) == VERSIONS
    cfg = dict(
        run="094",
        commit=RUN94,
        spec=SPEC,
        revision=INFO["revision"],
        split_hash=CFG["pilot_split"],
        versions=VERSIONS,
        seeds=SEEDS[1:],
        outer=5,
        inner=8,
        arms=ARM94,
        repeats=3,
        features=62,
        budget_per_mille=BUDGET83,
        device="CPU",
        epochs=None,
        cat_params=CB,
        platt=dict(C=10000, **LR),
        svm=CFG["svm"],
        forest=CFG["forest"],
        root_negative=2,
        nonroot_positive=3,
        calibrator=str(dict(candidates())["interaction"]),
        weights=[0.5, 0.5],
        tfidf_min_df=2,
        sublinear_tf=True,
        scale=0.12,
        clip=5,
        cutoff="2025-06-01",
        input_sha=INPUT94,
        bootstrap=2000,
        bootstrap_seed=8747,
    )
    print("CONFIG", json.dumps(cfg), flush=True)
    smoke = catboost.CatBoostClassifier(**{**CB, "iterations": 2}).fit(
        np.random.default_rng(94).normal(size=(40, 3)), np.arange(40) % 2
    )
    assert smoke.tree_count_ == 2 and smoke.get_all_params()["task_type"] == "CPU"
    print("SMOKE CPU OK", flush=True)
    y, orig, full, text, a, x = inputs()
    refx, refy, g, reffull, axes, ids = inputs93()
    assert (
        np.array_equal(y, refy) and np.array_equal(full, reffull) and np.array_equal(x, refx, equal_nan=True)
    )
    late = axes[:, 0]
    keep = full & late
    assert keep.sum() == 3704 and len(np.unique(g[keep])) == 2915
    core = cells(x)[0]
    masks = slices93(x, axes, g, keep)
    for i, tag in enumerate(CELLS94):
        assert np.array_equal(keep & (core == i), masks[tag])
    splits = preflight94(full, g, late, ids)
    bridge = np.load(verified("groups070.npy", BRIDGE["sha256"]), allow_pickle=False)
    tr, num, labels, cfg["pool"] = pool83(bridge, text, a)
    assert cfg["pool"] == ROOT_POOL
    print("ROOT POOL", cfg["pool"], flush=True)
    root_file = Path("root094.joblib")
    joblib.dump(fit_root83(tr, num, labels, cfg), root_file, compress=2)
    del tr, num, labels
    cfg["root_sha"] = digest(root_file)
    root = joblib.load(root_file)
    out = defaultdict(list)
    seals = {}
    deltas = defaultdict(list)
    for seed in SEEDS[1:]:
        acc = {
            (arm, route): (np.full(len(y), np.nan), np.zeros(len(y), bool))
            for arm in ARM94
            for route in ROUTES83
        }
        for k in range(1, 6):
            fold94(
                seed,
                k,
                splits[seed, k],
                (x, y, g, core, late, text, a, ids),
                root,
                root_file,
                cfg["root_sha"],
                out,
                seals,
                acc,
            )
        for (arm, route), (z, pred) in acc.items():
            assert np.array_equal(np.isfinite(z), keep)
            if route == "B1":
                assert np.array_equal(z[keep], acc["OOO", "B1"][0][keep])
                assert np.array_equal(pred, acc["OOO", "B1"][1])
            for tag, mask in masks.items():
                stats = stats83(y[mask], z[mask], pred[mask])
                out["metrics"].append(
                    dict(seed=seed, arm=arm, route=route, subset=tag, groups=len(np.unique(g[mask])), **stats)
                )
                if tag == "late":
                    print("HELD", seed, arm, route, stats, flush=True)
        for route in ("B3", "W50"):
            for arm, reference in PAIRS94:
                for rep in (1, 2, 3):
                    aa = arm + str(rep)
                    bb = reference if reference == "OOO" else reference + str(rep)
                    first, second = acc[bb, route][1], acc[aa, route][1]
                    deltas[route, arm, reference].append(second.astype(int) - first.astype(int))
                    for tag, mask in masks.items():
                        out["changes"].append(
                            dict(
                                seed=seed,
                                repeat=rep,
                                route=route,
                                arm=arm,
                                reference=reference,
                                subset=tag,
                                **changes88(y, g, first, second, mask),
                            )
                        )
    root_file.unlink()
    for (route, arm, reference), changes in deltas.items():
        assert len(changes) == 15
        out["bootstrap"].append(
            dict(route=route, arm=arm, reference=reference, **boot88(y, g, changes, keep))
        )
    assert len(seals) == 975 and len(out["folds"]) == 1950 and len(out["history"]) == 325
    for name, rows in out.items():
        pd.DataFrame(rows).to_csv(name + ".csv", index=False)
    cfg.update(
        seconds=time.monotonic() - start,
        held=int(keep.sum()),
        positive=int(y[keep].sum()),
        groups=len(np.unique(g[keep])),
        fits=len(out["history"]),
        pins=len(seals),
        b1_calibrations=25,
    )
    Path("config094.json").write_text(json.dumps(cfg, indent=2))
    print("DONE 094", cfg["seconds"], cfg["pins"], flush=True)
