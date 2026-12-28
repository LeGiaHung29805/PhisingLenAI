"""Offline verification and aggregate-only reporting of the paired 095 replay."""

import argparse
import json
import math
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

from .history_082 import check_folds, read, require, validate_files
from .leakage_guard import _digest
from .nested_083 import ROUTES83, evidence83
from .recall_095 import BITS95, CELLS95, EVENTS95, SIDES95
from .report_093 import METRICS, SEEDS, as_csv, index, records, validate_counts
from .report_094 import FOLDS, REPS, average, bad, counts, num
from .stage_095 import ARMS95, SPEC95, build

ROOT = Path("reports/kaggle-095")
PREV = Path("reports/kaggle-094")
PARTS = ("tune", "held")
SUBSETS = ("all", *CELLS95, "without_largest")
STATES = ("miss", "gain", "loss", "hit")
MODES = ("score_only", "cut_only", "joint")
DELTA = "B3_minus_W50"


def close(x, y):
    return math.isclose(float(x), float(y), rel_tol=0, abs_tol=1e-10)


def same_decision(row, prior):
    validate_counts(row)
    require(counts(row) == counts(prior), "094 count mismatch")
    for field in METRICS:
        require((not row[field] and not prior[field]) or close(row[field], prior[field]), "094 " + field)
    if "threshold" in row:
        require(
            close(row["threshold"], prior["threshold"]) and row["split_sha256"] == prior["split_sha256"],
            "094 split or cut",
        )


def validate_run():
    cfg = read(ROOT / "config095.json")
    prior = read(PREV / "config094.json")
    require(validate_files(PREV) > 0, "missing 094 proof")
    require(
        cfg["run"] == "095"
        and cfg["spec"] == SPEC95
        and tuple(cfg["arms"]) == ARMS95
        and cfg["pins"] == 300
        and cfg["fits"] == 100,
        "095 plan",
    )
    for k, v in prior.items():
        if k not in ("run", "commit", "spec", "arms", "seconds", "root_sha", "pins", "fits", "B1_fit"):
            require(cfg[k] == v, "094 drift " + k)
    for key in ("trees", "idf", "svm_iterations"):
        require(cfg["B1_fit"][key] == prior["B1_fit"][key], "B1 configuration")
    check_folds(ROOT)

    def subset(name, columns):
        rows = records(name, ROOT)
        ref = index([x for x in records(name, PREV) if x["arm"] in ARMS95], *columns)
        actual = index(rows, *columns)
        require(actual.keys() == ref.keys(), "replay coverage " + name)
        return actual, ref

    roles, old_roles = subset("roles", ["seed", "fold", "arm", "role"])
    matches, old_matches = subset("matches", ["seed", "fold", "arm"])
    require(
        len(roles) == 400 and len(matches) == 75 and roles == old_roles and matches == old_matches,
        "094 roles",
    )
    metrics, prior_m = subset("metrics", ["seed", "arm", "route", "subset"])
    for key, row in metrics.items():
        same_decision(row, prior_m[key])
    folds, prior_f = subset("folds", ["seed", "fold", "arm", "model", "part"])
    require(len(folds) == 600, "fold coverage")
    cuts = read(ROOT / "cuts.json")
    pins = index(
        [json.loads(x) for x in (ROOT / "pins.jsonl").read_bytes().splitlines()], "seed", "fold", "arm"
    )
    require(
        len(pins) == 100
        and len(cuts) == 300
        and {p for entry in pins.values() for p in entry["pins"].values()} == set(cuts),
        "pin coverage",
    )
    for key, row in folds.items():
        seed, k, arm, route, part = key
        same_decision(row, prior_f[key])
        ledger = pins[int(seed), int(k), arm]
        pin = ledger["pins"][route]
        hashes = ledger["hashes"]
        require(
            hashes["B1"] == cfg["root_sha"]
            and hashes["cal1"] == pins[int(seed), int(k), "OOO"]["hashes"]["cal1"],
            "ROOT changed",
        )
        binding = evidence83(route, hashes, float(row["threshold"]), ledger["pins"]["B1"])
        require(
            row["route"] == route + "-" + arm
            and pin == row["cut_sha256"]
            and all(
                cuts[pin]["cut"][j] == binding[j]
                for j in ("model_sha", "calibration_sha", "budget_per_mille")
            ),
            "wrong pin",
        )
        for role, proof in cuts[pin]["split"]["roles"].items():
            require(all(roles[seed, k, arm, role][f] == str(v) for f, v in proof.items()), "role mismatch")
        if part == "tune":
            require(
                num(row, "fp") <= num(row, "tune_cap") == (num(row, "negative") * 15 - 1) // 1000, "budget"
            )
    history, old_h = subset("history", ["seed", "fold", "arm"])
    losses, old_l = subset("loss", ["seed", "fold", "arm", "iteration"])
    require(len(history) == 100 and len(losses) == 18000, "trajectory")
    for key, row in history.items():
        require(
            all(
                row[k] == old_h[key][k]
                for k in ("learn", "positive", "cal", "b1_cal", "b3_cal", "iterations")
            ),
            "fit sizes",
        )
        for i in range(1, 181):
            val = losses[*key, str(i)]["loss"]
            require(float(val) > 0 and close(val, old_l[*key, str(i)]["loss"]), "loss")
            if i in (1, 60, 120, 180):
                require(close(val, row["loss_" + str(i)]), "checkpoint")
    log = [q["data"].strip() for q in read(ROOT / "kaggle-log.json") if q["stream_name"] == "stdout"]
    require(
        "SMOKE CPU OK" in log
        and "094 SPLITS VERIFIED 25" in log
        and sum(s.startswith("FIT {") for s in log) == 100
        and any(x.startswith("DONE 095 ") and x.endswith(" 300") for x in log),
        "log",
    )
    expected = {
        f"LOCK BEFORE HELD {s} {k} " + _digest([pins[int(s), int(k), a]["pins"] for a in ARMS95])
        for s in SEEDS
        for k in FOLDS
    }
    locks = [x for x in log if x.startswith("LOCK BEFORE HELD ")]
    require(len(locks) == 25 and set(locks) == expected, "pre-score pins")
    return folds, metrics


def validate_cell(r):
    require(all(r[k] in (0, 1) for k in BITS95) and r["n"] > 0, "bit mask")
    for route, tag in [("B3", "b3"), ("W50", "w")]:
        fields = [v for k, v in r.items() if k.startswith(route + "_")]
        require(all(0 <= v <= r["n"] for v in fields), "transition counts")
        changed = r[tag + "_before"] != r[tag + "_after"]
        require(sum(r[route + "_" + c] for c in MODES) == int(changed) * r["n"], "direction coverage")
        if r[tag + "_after"]:
            require(r[route + "_near"] == 0, "positive margin")
    require(r["B3_rises"] == r["W50_rises"], "inconsistent score directions")


def confusion(rows, bit):
    def n(label, detected):
        return sum(r["n"] for r in rows if r["label"] == label and r[bit] == detected)

    return n(1, 1), n(0, 1), n(0, 0), n(1, 0)


def state(r, route):
    return STATES[2 * r[route + "_before"] + r[route + "_after"]]


def aggregate(rows):
    return (
        Counter({key: sum(r[key] for r in rows) for key in rows[0] if key not in BITS95})
        if rows
        else Counter()
    )


def transitions(folds, metrics):
    buckets = defaultdict(list)
    raw = records("transitions", ROOT)
    index(raw, "seed", "fold", "repeat", "part", "subset", *BITS95)
    for row in raw:
        s, k, rep, part, tag = (row.pop(x) for x in ("seed", "fold", "repeat", "part", "subset"))
        require(
            s in SEEDS
            and k in FOLDS
            and rep in REPS
            and part in PARTS
            and tag in (SUBSETS if part == "held" else ("all",)),
            "invalid scope",
        )
        values = {field: int(v) for field, v in row.items()}
        validate_cell(values)
        for route in SIDES95:
            prev = folds[s, k, "OOO", route, part]
            trial = folds[s, k, "FREE" + rep, route, part]
            higher = float(trial["threshold"]) > float(prev["threshold"])
            require(values[route + "_higher_cut"] == values["n"] * higher, "cut direction")
        buckets[s, k, rep, part, tag].append(values)
    columns = [
        ("b1", "B1", "OOO"),
        ("b3_before", "B3", "OOO"),
        ("w_before", "W50", "OOO"),
        ("b3_after", "B3", "FREE"),
        ("w_after", "W50", "FREE"),
    ]
    pooled = defaultdict(list)
    for s in SEEDS:
        for rep in REPS:
            for k in FOLDS:
                for part in PARTS:
                    all_rows = buckets[s, k, rep, part, "all"]
                    for bit, route, name in columns:
                        arm = name + rep if name == "FREE" else name
                        require(
                            confusion(all_rows, bit) == counts(folds[s, k, arm, route, part]),
                            "fold transitions",
                        )
                    pooled[part, "all"].extend(all_rows)
                main = buckets[s, k, rep, "held", "all"]
                grouped = [row for tag in CELLS95 for row in buckets[s, k, rep, "held", tag]]

                def grouped_by_bits(items):
                    groups = defaultdict(list)
                    for row in items:
                        groups[tuple(row[k] for k in BITS95)].append(row)
                    return {key: aggregate(rows) for key, rows in groups.items()}

                require(grouped_by_bits(grouped) == grouped_by_bits(main), "URL partition")
            for tag in SUBSETS:
                subset = tag if tag != "all" else "late"
                sample = [r for k in FOLDS for r in buckets[s, k, rep, "held", tag]]
                for bit, route, name in columns:
                    arm = name + rep if name == "FREE" else name
                    require(
                        confusion(sample, bit) == counts(metrics[s, arm, route, subset]), "seed transitions"
                    )
                if tag != "all":
                    pooled["held", tag].extend(sample)
    return pooled


def event_masks(r):
    b, w = state(r, "b3"), state(r, "w")
    return [
        True,
        b == "gain",
        b == "loss",
        b == "gain" and w == "miss",
        b == "gain" and w == "gain",
        w == "gain",
        w == "loss",
    ]


def moment_check(pooled):
    moments = index(records("moments", ROOT), "part", "label", "event")
    require(len(moments) == 28, "moment coverage")
    for part in PARTS:
        for label in (0, 1):
            rows = [q for q in pooled[part, "all"] if q["label"] == label]
            for i, event in enumerate(EVENTS95):
                item = moments[part, str(label), event]
                n = sum(q["n"] for q in rows if event_masks(q)[i])
                require(n == int(item["n"]), "event size")
                if n < 25:
                    require(not item["p1"], "small cell")
                    continue
                require(close(float(item["B3_ds"]) / 2, item["W50_ds"]), "score contribution")
                for route in SIDES95:
                    s0, ds, dt, m0, m1 = (
                        float(item[route + "_" + v]) for v in ("start", "ds", "dt", "m0", "m1")
                    )
                    require(0 <= s0 <= 1 and close(m1 - m0, ds - dt), "margin identity")
    return moments


def flow_tables(pooled):
    flow, mechanism = [], []
    for (part, tag), cases in sorted(pooled.items()):
        for label in (1, 0):
            base = [x for x in cases if x["label"] == label]
            for b in STATES:
                for b1 in (0, 1):
                    rows = [q for q in base if state(q, "b3") == b and q["b1"] == b1]
                    groups = {w: aggregate([q for q in rows if state(q, "w") == w]) for w in STATES}
                    total = sum(q["n"] for q in rows)
                    require(sum(v["n"] for v in groups.values()) == total, "row partition")
                    miss = groups["miss"]
                    flow.append(
                        dict(
                            part=part,
                            subset=tag,
                            label=label,
                            b3=b,
                            b1=b1,
                            n=total,
                            **{"w_" + w: counts_["n"] for w, counts_ in groups.items()},
                            w_net=groups["gain"]["n"] - groups["loss"]["n"],
                            missed_rises=miss["W50_rises"],
                            missed_closer=miss["W50_closer"],
                            missed_near=miss["W50_near"],
                            missed_higher_cut=miss["W50_higher_cut"],
                        )
                    )
            for route, bit in [("B3", "b3"), ("W50", "w")]:
                for change in ("gain", "loss"):
                    rows = [x for x in base if state(x, bit) == change]
                    sums = aggregate(rows)
                    mechanism.append(
                        dict(
                            part=part,
                            subset=tag,
                            label=label,
                            route=route,
                            change=change,
                            n=sums["n"],
                            **{mode: sums[route + "_" + mode] for mode in MODES},
                        )
                    )
    return flow, mechanism


def summary_tables(folds, metrics):
    summary = []
    byseed = []
    for route in ROUTES83:
        for arm in ("OOO",) if route == "B1" else ("OOO", "FREE"):
            arms = ["OOO"] if arm == "OOO" else ["FREE" + i for i in REPS]
            sample = [metrics[s, a, route, "late"] for s in SEEDS for a in arms]
            held = [folds[s, k, a, route, "held"] for s in SEEDS for k in FOLDS for a in arms]
            summary.append(
                dict(
                    route=route,
                    arm=arm,
                    **average(sample),
                    folds=len(held),
                    violations=sum(map(bad, held)),
                    worst_fpr=max(float(x["fpr"]) for x in held),
                    pass80=sum(q["pass80"] == "True" for q in sample),
                    pass90=sum(q["pass90"] == "True" for q in sample),
                )
            )
        if route != "B1":
            for seed in SEEDS:
                for rep in REPS:
                    a, b = [metrics[seed, v, route, "late"] for v in ("FREE" + rep, "OOO")]
                    byseed.append(
                        dict(
                            seed=seed,
                            repeat=rep,
                            route=route,
                            **{
                                "delta_" + f: float(a[f]) - float(b[f]) for f in ("tp", "fp", "recall", "fpr")
                            },
                        )
                    )
    return summary, byseed


def chart95(rows):
    """Show why gains on the B3 subset differ from the full W50 net change."""
    cases = [r for r in rows if r["label"] == 1 and r["part"] == "held" and r["subset"] == "all"]
    gains = [r for r in cases if r["b3"] == "gain"]
    n = sum(r["n"] for r in gains)
    prior, new, miss = [sum(r[k] for r in gains) for k in ("w_hit", "w_gain", "w_miss")]
    require(prior + new + miss == n, "unexpected W50 losses on rescued B3 pages")
    total_added = sum(r["w_gain"] for r in cases)
    total_lost = sum(r["w_loss"] for r in cases)
    require(not any(q["w_gain"] for q in cases if q["b3"] == "loss"), "W50 gain on B3 loss")

    def per(value):
        return f"{value / 15:.2f}".replace(".", ",")

    def pct(value):
        return f"{100 * value / n:.2f}%".replace(".", ",")

    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="510" viewBox="0 0 1040 510" role="img" aria-labelledby="title" font-family="Segoe UI,Arial,sans-serif">',
        '<title id="title">Phần trùng giữa các ca B3 phát hiện thêm và các ca W50 đã nhận ra</title>',
        '<rect width="1040" height="510" rx="12" fill="#f6f9fc"/>',
    ]

    def label(x, y, text, size=16, color="#162f45", weight=400):
        lines.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{text}</text>'
        )

    def rect(x, y, w, h, fill):
        lines.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>')

    label(32, 44, f"Trong {per(n)} ca phishing B3 phát hiện thêm, W50 đã bắt được bao nhiêu?", 24, weight=700)
    label(
        32,
        76,
        "Lượt 095  /  1.365 trang phishing  /  Trung bình qua 5 seed và 3 lần ghép nhóm",
        16,
        "#48617b",
    )
    x = 32
    for j, (v, title, c) in enumerate(
        zip(
            (prior, new, miss),
            ("W50 đã bắt từ trước", "W50 phát hiện thêm", "W50 vẫn bỏ sót"),
            ("#225679", "#00776c", "#99541c"),
            strict=True,
        )
    ):
        width = round(976 * v / n, 3)
        rect(x, 103, width, 42, c)
        x += width
        col = 32 + 329 * j
        rect(col, 176, 12, 12, c)
        label(col + 23, 188, title, 17)
        label(col + 23, 226, per(v) + " ca    " + pct(v), 23, c, 700)
    rect(32, 259, 976, 1, "#c4d3df")
    label(32, 302, "Trên toàn bộ 1.365 trang phishing", 21, weight=700)
    label(32, 339, f"W50 còn phát hiện thêm {per(total_added - new)} ca dù quyết định B3 không đổi.", 17)
    for x, h, v, c in [
        (32, "W50 phát hiện thêm", total_added, "#00776c"),
        (361, "W50 mất ca cũ", total_lost, "#99541c"),
        (690, "W50 tăng ròng", total_added - total_lost, "#225679"),
    ]:
        label(x, 390, h, 16)
        label(x, 432, per(v) + " ca", 30, c, 700)
    label(32, 477, "Số ca là trung bình mỗi lần chấm. Tổng được tính trước khi làm tròn.", 15, "#48617b")
    return ("\n".join([*lines, "</svg>"]) + "\n").encode()


def tables():
    folds, metrics = validate_run()
    pooled = transitions(folds, metrics)
    moment_check(pooled)
    flow, mechanism = flow_tables(pooled)
    summary, byseed = summary_tables(folds, metrics)
    old = [r for r in records("changes", PREV) if r["arm"] == "FREE" and r["reference"] == "OOO"]
    changes = records("changes", ROOT)
    require(
        index(old, "seed", "route", "repeat", "subset")
        == index(changes, "seed", "route", "repeat", "subset"),
        "094 changes mismatch",
    )
    boot = index(records("bootstrap", ROOT), "route")
    require(set(boot) == {("B3",), ("W50",), (DELTA,)}, "bootstrap coverage")
    ref = [r for r in records("bootstrap", PREV) if r["arm"] == "FREE" and r["reference"] == "OOO"]
    require(all(boot[q["route"],] == q for q in ref), "094 bootstrap disagreement")
    moved = []
    for route in (*SIDES95, DELTA):
        r = boot[route,]
        require(r["groups"] == "2915" and r["bootstrap"] == "2000", "bootstrap sizes")
        estimates = {}
        for col in ("recall", "fpr"):
            a, b = [mean(x["delta_" + col] for x in byseed if x["route"] == key) for key in SIDES95]
            estimates[col] = {"B3": a, "W50": b, DELTA: a - b}[route]
            require(float(r[col + "_low"]) <= float(r[col + "_high"]), "bootstrap limits")
        moved.append(dict(**r, **estimates))
    for label in (0, 1):
        rows = [q for q in flow if q["part"] == "held" and q["subset"] == "all" and q["label"] == label]
        for route in SIDES95:
            subset = [q for q in changes if q["route"] == route and q["subset"] == "late"]
            for kind, field in zip(
                ("gain", "loss"), ("rescued", "lost") if label else ("added_fp", "fixed_fp"), strict=True
            ):
                total = sum(num(x, field) for x in subset)
                tally = (
                    sum(q["w_" + kind] for q in rows)
                    if route == "W50"
                    else sum(q["n"] for q in rows if q["b3"] == kind)
                )
                require(total == tally, "cases do not balance")
    out = {"summary": summary, "flow": flow, "directions": mechanism, "paired": moved, "seed_changes": byseed}
    files = {k + ".csv": as_csv(v) for k, v in out.items()}
    files["overlap.svg"] = chart95(flow)
    return files


def check():
    proof = read(ROOT / "sha256.json")
    cfg = read(ROOT / "config095.json")
    require(proof["private"] and proof["version"] >= 1 and proof["commit"] == cfg["commit"], "metadata")
    expected = {
        p.name for p in ROOT.iterdir() if p.is_file() and p.name not in ("sha256.json", ".gitattributes")
    }
    require(expected == set(proof["files"]) and validate_files(ROOT) == len(expected), "manifest")
    for name, data in tables().items():
        require((ROOT / name).read_bytes() == data, "replay " + name)
    with TemporaryDirectory() as tmp:
        job = Path(tmp) / "script"
        build(job, cfg["commit"])
        local = (job / "train.py").read_bytes()
        meta = read(job / "kernel-metadata.json")
        require(
            meta["id"] == proof["slug"]
            and meta["is_private"]
            and not (meta["enable_gpu"] or meta["enable_internet"]),
            "wrong runtime",
        )
        require(
            sha256(local).hexdigest() == proof["script_lf"]
            and proof["pull_windows"]
            in (proof["script_lf"], sha256(local.replace(b"\n", b"\r\n")).hexdigest()),
            "script drift",
        )
    print("095 OK | 100 B3 fits, 300 pins, 094 counts and decisions reproduced")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--check", action="store_true")
    if cli.parse_args().check:
        check()
    else:
        for name, data in tables().items():
            (ROOT / name).write_bytes(data)
