"""Frozen held predictions only. All exports are counts or aggregates."""
import numpy as np

if "CFG" not in globals():
    from .leakage_guard import _require

ARMS86 = ("miss", "caught", "benign")


def select86(y, full, cell, votes, scores, limits, groups):
    _require(scores.shape == (5, len(y)) == limits.shape and np.isfinite(limits).all(),
             "five held passes required")
    _require(all(votes[k].shape == scores.shape and np.isin(votes[k], [0, 1]).all()
                 for k in ("B1", "B3", "W50")), "invalid votes")
    path = full & (cell//4 == 3)
    _require(np.isfinite(scores[:, path]).all() and np.array_equal(
        votes["W50"][:, path], scores[:, path] >= limits[:, path]), "score/vote mismatch")
    pos = path & (y == 1)
    missed = pos & (votes["W50"] == 0).all(axis=0)
    joint = missed & (votes["B1"] == 0).all(axis=0) & (votes["B3"] == 0).all(axis=0)
    target = joint & ((limits-scores) > 0.10).all(axis=0)
    stages = dict(positive=pos, always_missed=missed, joint=joint, far_joint=target,
                  cell_12=target & (cell == 12), cell_13=target & (cell == 13))
    rows = [dict(stage=name, n=int(m.sum()), groups=len(np.unique(groups[m]))) for name, m in stages.items()]
    eligible = path & ~np.isin(groups, groups[target])
    controls = dict(caught=pos & (votes["W50"] == 1).all(axis=0), benign=path & (y == 0))
    for name, mask in controls.items():
        rows.append(dict(stage=name+"_before", n=int(mask.sum()), groups=len(np.unique(groups[mask]))))
        controls[name] = mask & eligible
        others = controls[name]
        rows.append(dict(stage=name, n=int(others.sum()), groups=len(np.unique(groups[others]))))
    return {"miss": target, **controls}, rows


def mixed86(name, keys, labels, target):
    _require(len(keys) == len(labels) == len(target) and (keys >= 0).all(), "invalid partition")
    _, code, n = np.unique(keys, return_inverse=True, return_counts=True)
    code = code.ravel()
    positives = np.bincount(code, weights=labels, minlength=len(n))
    mixed = (positives > 0) & (positives < n)
    return dict(key=name, n=len(keys), unique=len(n), mixed=int(mixed.sum()),
                mixed_rows=int(mixed[code].sum()), target=int(target.sum()),
                target_repeated=int((target & (n[code] > 1)).sum()),
                target_conflicts=int((mixed[code] & target).sum()))


def align86(arms, strata, groups, minimum=5):
    """Standardize both control rates to the same supported target rows."""
    miss = arms["miss"]
    _require(not any(np.intersect1d(groups[miss], groups[arms[k]]).size for k in ARMS86[1:]),
             "controls share a target group")
    _require(np.max(sum(m.astype(int) for m in arms.values())) == 1, "row overlap")
    weights = {key: np.zeros(len(strata)) for key in ARMS86}
    support = []
    for s in np.unique(strata[miss]):
        m = {k: v & (strata == s) for k, v in arms.items()}
        ns = {key: int(t.sum()) for key, t in m.items()}
        gs = {key+"_groups": len(np.unique(groups[t])) for key, t in m.items()}
        ok = min(gs[k+"_groups"] for k in ARMS86[1:]) >= minimum
        support.append(dict(cell=int(s//6), late=int(s%6//3), lang=("en","other","unknown")[s%3],
                            supported=int(ok), **ns, **gs))
        if ok:
            for key in ARMS86:
                weights[key][m[key]] = ns["miss"]/ns[key]
    _require(np.allclose([w.sum() for w in weights.values()], weights["miss"].sum()), "unequal weights")
    return weights, support


def indicators86(x, flags, dom, ctx):
    """Separate current model inputs, historical diagnostics and static observations."""
    fresh = {k: v == 1 for k, v in flags.items() if not k.startswith("target_")}
    a, b = fresh["input_sensitive"], fresh["identity_only"]
    _require(np.array_equal(a, ctx["sensitive"] > 0), "sensitive definition drift")
    page = fresh["error_hint"] | fresh["challenge_hint"]
    thin = fresh["body_short"]
    request = a | b
    combined = dict(
        page_error_or_challenge=page,
        thin_or_wall=thin | page,
        any_request=request,
        request_without_b3_password_otp=request & (x[:,32] == 0) & (x[:,33] == 0),
        external_without_b3_cross_domain=fresh["request_external"] & (x[:,35] == 0),
        request_no_usable_links=request & (dom["usable_links"] == 0),
        request_missing_explicit_destination_event=fresh["no_submit_destination"] & fresh["request_event"],
        no_request_with_login_context=~request & (ctx["login"] > 0),
        no_request_with_iframe=~request & (x[:,40] > 0),
        no_request_with_redirect=~request & ((x[:,42] > 0) | (x[:,43] > 0)),
    )
    b3 = dict(form=x[:,30] > 0, post=x[:,31] > 0, password=x[:,32] > 0, otp=x[:,33] > 0,
              cross_domain=x[:,35] > 0, iframe=x[:,40] > 0, meta_refresh=x[:,42] > 0,
              inline_redirect=x[:,43] > 0, missing_title=x[:,44] > 0, brand_conflict=x[:,61] > 0)
    blocks = dict(B3=b3, DOM059={k: v > 0 for k, v in dom.items()},
                  CTX073={k: v > 0 for k, v in ctx.items()}, STATIC086=fresh, JOINT=combined)
    buckets = {}
    left = np.ones(len(a), dtype=bool)
    for name, flag in (("wall", page), ("short", thin), ("sensitive", a), ("identity", b),
                       ("other", np.ones_like(left))):
        buckets[name] = left & flag
        left &= ~flag
    _require((sum(buckets.values()) == 1).all(), "invalid page categories")
    blocks["BUCKET"] = buckets
    return blocks


def frequency86(blocks, arms, weights, groups):
    rows = []
    for key, use in arms.items():
        _, inv, counts = np.unique(groups[use], return_inverse=True, return_counts=True)
        group_weight = 1/counts[inv.ravel()]
        wt = weights[key][use]
        for block, measures in blocks.items():
            for name, values in measures.items():
                z = values[use].astype(int)
                rows.append(dict(arm=key, family=block, indicator=name, n=len(z), groups=len(counts),
                                 hits=int(z.sum()), hit_groups=len(np.unique(groups[use][z == 1])),
                                 rate=float(z.mean()), equal_group_rate=float(np.average(z, weights=group_weight)),
                                 supported_n=int((wt > 0).sum()), supported_hits=int(z[wt > 0].sum()),
                                 standardized=float(np.average(z, weights=wt)) if wt.sum() else None))
    return rows

def inspect86(y, full, x, groups, axes, cell, scores, votes, limits):
    _require(len(y) == INFO86["rows"] and int(full.sum()) == INFO86["full"], "input coverage")
    controls, flow = select86(y, full, cell, votes, scores["W50"], limits, groups)
    _require([d["n"] for d in flow[:6]] == [1570, 266, 193, 179, 52, 127], "085 cohort drift")
    target = controls["miss"]
    with np.load(verified("snapshot086.npz", INFO86["sha256"]), allow_pickle=False) as data:
        _require(np.array_equal(data["source"], y), "source labels differ")
        flags = data["flags"]
        _require(flags.shape == (len(y), len(INFO86["names"])) and (flags[~full] == -1).all()
                 and np.isin(flags[full], [0, 1]).all(), "invalid snapshot flags")
        flags = dict(zip(INFO86["names"], flags.T, strict=True))
        label_checks = [mixed86(k, data[k], y, target) for k in ("snapshot_id", "url_hash", "content_hash")]
        _, html_codes = np.unique(data["content_hash"][full], return_inverse=True)
    parts = partitions65(full, x[full])
    # Equality classes, not comparable integer IDs.
    pair = np.unique(np.column_stack((html_codes.ravel(), parts["html"])), axis=0)
    _require(len(pair) == len(np.unique(parts["html"])) == len(np.unique(html_codes)), "snapshot drift")
    for k in ("visible", "dom_all"):
        label_checks.append(mixed86(k, parts[k], y[full], target[full]))
    _, final = np.unique(groups, return_inverse=True)
    label_checks.append(mixed86("final_group", final.ravel(), y, target))
    with np.load(verified("dom059.npz", DOM86["sha256"]), allow_pickle=False) as d:
        dom = d["values"]
    context = np.load(verified("context073.npy", CTX86["sha256"]), allow_pickle=False)
    for table in (dom, context):
        _require(table.shape == (len(y), 21) and np.isnan(table[~full]).all()
                 and np.isfinite(table[full]).all(), "DOM coverage")
    _require((context[full] > 0).sum(0).tolist() == CTX86["counts"], "content mismatch")
    dom = dict(zip(DOM86["names"], dom.T, strict=True))
    context = dict(zip(sum(CTX86["blocks"].values(), []), context.T, strict=True))
    late, other, unknown = axes.T
    _require(not np.any(other & unknown), "invalid language axes")
    strata = cell*6 + 3*late + other.astype(int) + 2*unknown
    weights, overlap = align86(controls, strata, groups)
    blocks = indicators86(x, flags, dom, context)
    freq = frequency86(blocks, controls, weights, groups)
    source = []
    info = {k: v == 1 for k, v in flags.items() if k.startswith("target_")}
    info["target_only_page"] = info["target_on_page"] & ~info["target_host"]
    info["target_not_on_page"] = info["target_known"] & ~info["target_on_page"]
    counts, quantiles, cross = [], [], []
    for key, use in controls.items():
        _, size = np.unique(groups[use], return_counts=True)
        counts.append(dict(arm=key, n=int(use.sum()), groups=len(size), largest=int(size.max()),
                           top_five=int(np.sort(size)[-5:].sum()), singletons=int((size == 1).sum()),
                           covered=int((weights[key] > 0).sum()),
                           covered_groups=len(np.unique(groups[weights[key] > 0]))))
        if key != "benign":
            for name, value in info.items():
                source.append(dict(arm=key, evidence=name, n=int(use.sum()),
                                   known=int(info["target_known"][use].sum()), hits=int(value[use].sum())))
        measures = dict(html_bytes=x[:,28], tags=x[:,29], text_ratio=x[:,49], completeness=x[:,51],
                        links=dom["usable_links"], score_b1=scores["B1"].mean(axis=0),
                        score_b3=scores["B3"].mean(axis=0), score_w50=scores["W50"].mean(axis=0),
                        gap_w50=(limits-scores["W50"]).mean(axis=0))
        for name, values in measures.items():
            vals = values[use]
            _require(np.isfinite(vals).all(), "quantile coverage")
            lo, mid, hi = np.quantile(vals, [.25, .5, .75])
            quantiles.append(dict(arm=key, measure=name, n=len(vals), q25=lo, median=mid, q75=hi))
        for name, select in blocks["BUCKET"].items():
            chosen = use & select
            cross.append(dict(arm=key, category=name, n=int(chosen.sum()),
                              groups=len(np.unique(groups[chosen])),
                              login=int((chosen & (context["login"] > 0)).sum()),
                              script=int((chosen & (flags["script"] == 1)).sum()),
                              frame=int((chosen & (x[:,40] > 0)).sum()),
                              redirect=int((chosen & ((x[:,42] > 0) | (x[:,43] > 0))).sum()),
                              external=int((chosen & (flags["request_external"] == 1)).sum()),
                              identity_only=int((chosen & (flags["identity_only"] == 1)).sum()),
                              sensitive=int((chosen & (flags["input_sensitive"] == 1)).sum()),
                              no_explicit=int((chosen & (flags["no_submit_destination"] == 1)).sum()),
                              target_visible=int((chosen & info["target_on_page"]).sum()) if key != "benign" else None))
    return dict(flow=flow, consistency=label_checks, evidence=source, strata=overlap,
                frequency=freq, groups=counts, distributions=quantiles, categories=cross)
