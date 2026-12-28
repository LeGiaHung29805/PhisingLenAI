"""Post-lock paired diagnostics. Only counts and pooled moments leave the job."""

import numpy as np

BITS95 = ("label", "b1", "b3_before", "b3_after", "w_before", "w_after")
SIDES95 = ("B3", "W50")
CELLS95 = ("http_root", "http_path", "https_root", "https_path")
EVENTS95 = ("all", "b3_gain", "b3_loss", "gain_w_missed", "gain_w_new", "w_gain", "w_loss")


def mechanisms95(before, after, score_delta, cut_delta):
    # Attribute direction, not a unique causal share. Never score against a foreign cut.
    direction = after.astype(int) - before.astype(int)
    by_score = direction * score_delta > 0
    by_cut = -direction * cut_delta > 0
    assert np.array_equal(direction != 0, by_score | by_cut)
    return {"score_only": by_score & ~by_cut, "cut_only": by_cut & ~by_score, "joint": by_score & by_cut}


def paired95(old, new, t0, t1):
    n = len(old["B1"])
    assert np.array_equal(old["B1"], new["B1"]) and t0["B1"] == t1["B1"]
    for scores in (old, new):
        assert all(v.shape == (n,) and np.all((v >= 0) & (v <= 1)) for v in scores.values())
        assert np.allclose(scores["W50"], (scores["B1"] + scores["B3"]) / 2, rtol=0, atol=1e-13)
    bits = [old["B1"] >= t0["B1"]]
    counts = {}
    moments = {"p1": old["B1"]}
    for key in SIDES95:
        s0, s1 = old[key], new[key]
        m0, m1 = s0 - t0[key], s1 - t1[key]
        before, after = m0 >= 0, m1 >= 0
        bits.extend((before, after))
        ds, dt = s1 - s0, t1[key] - t0[key]
        assert np.allclose(m1 - m0, ds - dt, atol=1e-13, rtol=0)
        for tag, mask in mechanisms95(before, after, ds, dt).items():
            counts[key + "_" + tag] = mask
        counts.update(
            {
                key + "_rises": ds > 0,
                key + "_closer": m1 > m0,
                key + "_near": (m1 < 0) & (m1 >= -0.05),
                key + "_higher_cut": np.full(n, dt > 0),
            }
        )
        moments.update(
            {
                key + "_start": s0,
                key + "_ds": ds,
                key + "_dt": np.full(n, dt),
                key + "_m0": m0,
                key + "_m1": m1,
            }
        )
    assert np.allclose(moments["W50_ds"], moments["B3_ds"] / 2, rtol=0, atol=1e-13)
    return bits, counts, moments


def tally95(output, moments, seed, k, rep, part, y, core, largest, old, new, t0, t1):
    bits, quantities, values = paired95(old, new, t0, t1)
    _b1, b0, b, w0, w = bits
    masks = {"all": np.ones(len(y), bool)}
    if part == "held":
        masks.update({tag: core == i for i, tag in enumerate(CELLS95)})
        masks["without_largest"] = ~largest
    code = np.asarray(y, dtype=int)
    for bit in bits:
        code = code * 2 + bit
    assert np.all((0 <= code) & (code < 64))
    for tag, mask in masks.items():
        cells = np.bincount(code[mask], minlength=64)
        hist = {
            key: np.bincount(code[mask], weights=v[mask].astype(int), minlength=64).astype(int)
            for key, v in quantities.items()
        }
        for i in np.flatnonzero(cells):
            flags = {key: int((i >> (5 - j)) & 1) for j, key in enumerate(BITS95)}
            output.append(
                dict(
                    seed=seed,
                    fold=k,
                    repeat=rep,
                    part=part,
                    subset=tag,
                    **flags,
                    n=int(cells[i]),
                    **{key: int(v[i]) for key, v in hist.items()},
                )
            )
    gain = ~b0 & b
    events = [np.ones(len(y), bool), gain, b0 & ~b, gain & ~w0 & ~w, gain & ~w0 & w, ~w0 & w, w0 & ~w]
    for label in (0, 1):
        for tag, mask in zip(EVENTS95, events, strict=True):
            take = mask & (y == label)
            row = moments[part, label, tag]
            row["n"] += int(take.sum())
            for field, vector in values.items():
                row[field] += float(vector[take].sum())


def finish95(moments):
    rows = []
    for (part, label, event), sums in sorted(moments.items()):
        count = sums["n"]
        row = {"part": part, "label": label, "event": event, "n": count}
        if count >= 25:
            row.update({key: v / count for key, v in sums.items() if key != "n"})
        rows.append(row)
    return rows
