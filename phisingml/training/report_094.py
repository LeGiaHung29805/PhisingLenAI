"""Audit 094 using aggregate evidence only. No training or access to dataset rows."""

import argparse
import json
import math
from hashlib import sha256
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

from .history_082 import check_folds, read, require, validate_files
from .leakage_guard import ROLES, _digest
from .nested_083 import ROUTES83, evidence83
from .report_093 import COUNTS, METRICS, SEEDS, as_csv, index, records, validate_counts
from .stage_087 import pinned
from .stage_094 import build
from .url_structure_094 import ARM94, CELLS94, MASKS94, PAIRS94

ROOT = Path("reports/kaggle-094")
PREV = Path("reports/kaggle-093")
REPS = ("1", "2", "3")
TAGS = ("late", *CELLS94, "without_largest", "en", "other", "unknown")
FOLDS = ("1", "2", "3", "4", "5")


def counts(row):
    return tuple(int(row[k]) for k in COUNTS)


def num(row, k):
    return int(row[k])


def arm_id(name, rep):
    return name if name == "OOO" else name + rep


def bad(row):
    return 50 * num(row, "fp") >= num(row, "negative")


def check_matches(block):
    """The old slots are shared. Compare the corresponding label-stratified profiles."""
    require(set(block) == set(MASKS94), "four matching policies")
    base = block["BOTH"]
    for policy, r in block.items():
        for col in (
            "capacity",
            "matched_groups",
            "missing",
            "slots_sha",
            "swapped",
            *[f"old_{i}" for i in range(8)],
        ):
            require(r[col] == base[col], "slots changed")
        n, groups, short = (num(r, k) for k in ("swapped", "matched_groups", "missing"))
        require(0 < groups <= n and short >= 0 and groups + short == num(r, "capacity"), "donor coverage")
        old, new = ([num(r, f"{tag}_{j}") for j in range(8)] for tag in ("old", "new"))
        require(min(*old, *new) >= 0 and sum(old) == sum(new) == n, "URL counts")
        mask = MASKS94[policy]
        for i in range(8):
            cell = [j for j in range(8) if j & (4 | mask) == i]
            require(sum(old[j] - new[j] for j in cell) == 0, "URL profile")


def audit_roles(roles, ref, seed, k, arm, match):
    for role in ROLES:
        a = roles[seed, k, arm, role]
        b = ref[seed, k, role]
        require(a["n"] == b["n"] and a["groups"] == b["groups"], "size changed")
        same = arm == "OOO" or role != "learn"
        for field in ("members_sha256", "groups_sha256", "order_sha"):
            require((a[field] == b[field]) == same, "foreign role or unchanged learning set")
        if not same:
            require(
                0 < num(match, "swapped") <= num(a, "n") and num(match, "capacity") <= num(a, "groups") // 4,
                "support",
            )


def audit_log(pins):
    log = [x["data"].strip() for x in read(ROOT / "kaggle-log.json") if x["stream_name"] == "stdout"]
    require("SMOKE CPU OK" in log and "094 SPLITS VERIFIED 25" in log, "preflight")
    require(
        sum(x.startswith("FIT {") for x in log) == 325
        and any(x.startswith("DONE 094 ") and x.endswith(" 975") for x in log),
        "completion",
    )
    locks = set()
    for line in log:
        if not line.startswith("LOCK BEFORE HELD "):
            continue
        _, _, _, seed, k, h = line.split()
        require(
            (seed, k) not in locks and h == _digest([pins[int(seed), int(k), a]["pins"] for a in ARM94]),
            "log pin mismatch",
        )
        locks.add((seed, k))
    require(len(locks) == 25, "incomplete lock set")


def validate():
    cfg = read(ROOT / "config094.json")
    old = pinned("083", "config083.json")
    require(cfg["run"] == "094" and cfg["spec"] == "8226bc61754fb78c8d1b77a31bbbfdb591072784", "plan drift")
    for key in (
        "revision",
        "split_hash",
        "pool",
        "cat_params",
        "platt",
        "svm",
        "forest",
        "root_negative",
        "nonroot_positive",
        "seeds",
        "budget_per_mille",
        "weights",
        "tfidf_min_df",
        "sublinear_tf",
        "scale",
        "clip",
    ):
        require(cfg[key] == old[key], "083 changed " + key)
    for key in ("versions", "input_sha", "cutoff", "bootstrap", "bootstrap_seed", "device", "features"):
        require(cfg[key] == pinned("093", "config093.json")[key], "093 changed " + key)
    require(
        cfg["arms"] == ARM94
        and cfg["fits"] == 325
        and cfg["pins"] == 975
        and cfg["held"] == 3704
        and cfg["groups"] == 2915
        and cfg["positive"] == 1365
        and cfg["b1_calibrations"] == 25
        and cfg["repeats"] == 3,
        "incomplete run",
    )
    check_folds(ROOT)
    folds = index(records("folds", ROOT), "seed", "fold", "arm", "model", "part")
    roles = index(records("roles", ROOT), "seed", "fold", "arm", "role")
    metrics = index(records("metrics", ROOT), "seed", "arm", "route", "subset")
    expected = index([r for r in records("roles", PREV) if r["arm"] == "OOO"], "seed", "fold", "role")
    control = index([r for r in records("folds", PREV) if r["arm"] == "OOO"], "seed", "fold", "part")
    matches = index(records("matches", ROOT), "seed", "fold", "arm")
    history = index(records("history", ROOT), "seed", "fold", "arm")
    losses = index(records("loss", ROOT), "seed", "fold", "arm", "iteration")
    pins = index(
        [json.loads(s) for s in (ROOT / "pins.jsonl").read_bytes().splitlines()], "seed", "fold", "arm"
    )
    seals = read(ROOT / "cuts.json")
    require(
        len(seals) == 975
        and len(pins) == 325
        and set(seals) == {pin for r in pins.values() for pin in r["pins"].values()},
        "pin coverage",
    )
    audit_log(pins)
    require(
        tuple(map(len, (folds, roles, matches, metrics, history, losses)))
        == (1950, 1300, 300, 1755, 325, 58500),
        "missing or extra output",
    )
    for r in [*folds.values(), *metrics.values()]:
        validate_counts(r)
    for seed in SEEDS:
        for k in FOLDS:
            for rep in REPS:
                check_matches({a: matches[seed, k, a + rep] for a in MASKS94})
            for arm in ARM94:
                keys = (seed, k, arm)
                audit_roles(roles, expected, *keys, matches.get(keys))
                fit = history[keys]
                require(
                    int(fit["iterations"]) == 180
                    and max(int(fit[j]) for j in ("b1_cal", "b3_cal")) < 2000
                    and fit["learn"] == expected[seed, k, "learn"]["n"]
                    and int(fit["positive"]) == float(expected[seed, k, "learn"]["positive"]),
                    "fit support",
                )
                for i in range(1, 181):
                    loss = float(losses[*keys, str(i)]["loss"])
                    require(math.isfinite(loss) and loss > 0, "loss")
                    if i in (1, 60, 120, 180):
                        require(loss == float(fit["loss_" + str(i)]), "loss checkpoint")
                ledger = pins[int(seed), int(k), arm]
                hashes = ledger["hashes"]
                require(
                    hashes["B1"] == cfg["root_sha"]
                    and hashes["cal1"] == pins[int(seed), int(k), "OOO"]["hashes"]["cal1"],
                    "ROOT drift",
                )
                for route in ROUTES83:
                    pin = ledger["pins"][route]
                    entry = seals[pin]
                    split = entry["split"]
                    require(
                        split["revision"] == cfg["revision"] and split["grouping"] == "bridge-time-url-094",
                        "split version",
                    )
                    for role, obj in split["roles"].items():
                        require(all(roles[*keys, role][f] == str(v) for f, v in obj.items()), "role binding")
                    evidence = evidence83(route, hashes, entry["cut"]["threshold"], ledger["pins"]["B1"])
                    for field in ("model_sha", "calibration_sha", "budget_per_mille"):
                        require(entry["cut"][field] == evidence[field], "artifact mismatch")
                    for part in ("tune", "held"):
                        z = folds[*keys, route, part]
                        require(
                            z["route"] == route + "-" + arm
                            and z["cut_sha256"] == pin
                            and z["n"] == roles[*keys, part]["n"],
                            "wrong cut",
                        )
                        if part == "tune":
                            require(
                                num(z, "fp") <= num(z, "tune_cap") == (num(z, "negative") * 15 - 1) // 1000,
                                "FP cap",
                            )
                        if route == "B3" and arm == "OOO":
                            require(counts(z) == counts(control[seed, k, part]), "093 failed to reproduce")
                        if route == "B1":
                            base = folds[seed, k, "OOO", "B1", part]
                            require(
                                counts(z) == counts(base) and z["threshold"] == base["threshold"], "B1 drift"
                            )
        for arm in ARM94:
            for route in ROUTES83:
                late = metrics[seed, arm, route, "late"]
                require((late["n"], late["positive"], late["groups"]) == ("3704", "1365", "2915"), "target")
                for col in COUNTS:
                    require(
                        sum(num(folds[seed, k, arm, route, "held"], col) for k in FOLDS) == num(late, col),
                        "fold coverage",
                    )
                    for partition in (CELLS94, ("en", "other", "unknown")):
                        require(
                            sum(num(metrics[seed, arm, route, t], col) for t in partition) == num(late, col),
                            "partition",
                        )
    return folds, metrics, matches


def average(rows):
    return {key: mean(float(row[key]) for row in rows) for key in (*COUNTS, *METRICS)}


def comparison_tables(folds, metrics, matches):
    shifts = index(records("changes", ROOT), "seed", "repeat", "route", "arm", "reference", "subset")
    boots = index(records("bootstrap", ROOT), "route", "arm", "reference")
    require(len(shifts) == 2430 and len(boots) == 18, "comparison coverage")
    summary = []
    strata = []
    by_rep = []
    contrasts = []
    effects = []
    for route in ROUTES83:
        for name in ("OOO", *MASKS94):
            ids = [name] if name == "OOO" else [name + r for r in REPS]
            for arm in ids:
                sample = [metrics[s, arm, route, "late"] for s in SEEDS]
                held = [folds[s, k, arm, route, "held"] for s in SEEDS for k in FOLDS]
                by_rep.append(
                    dict(
                        route=route,
                        arm=arm,
                        **average(sample),
                        violations=sum(map(bad, held)),
                        failures=sum(map(bad, sample)),
                        max_fpr=max(float(r["fpr"]) for r in held),
                    )
                )
            held = [folds[s, k, arm, route, "held"] for s in SEEDS for k in FOLDS for arm in ids]
            for tag in TAGS:
                sample = [metrics[s, arm, route, tag] for s in SEEDS for arm in ids]
                coverage = {tuple(x[key] for key in ("n", "groups", "positive", "negative")) for x in sample}
                require(len(coverage) == 1, "inconsistent support")
                n, ng, pos, neg = next(iter(coverage))
                item = dict(
                    route=route,
                    arm=name,
                    subset=tag,
                    n=n,
                    groups=ng,
                    positive=pos,
                    negative=neg,
                    **average(sample),
                )
                strata.append(item)
                if tag == "late":
                    summary.append(
                        dict(
                            **item,
                            mean_fold_auc=mean(float(r["auc"]) for r in held),
                            violations=sum(map(bad, held)),
                            folds=len(held),
                            worst_fold_fpr=max(float(r["fpr"]) for r in held),
                            min_cut=min(float(r["threshold"]) for r in held),
                            max_cut=max(float(r["threshold"]) for r in held),
                            seeds_repeats=len(sample),
                            violating_seeds=sum(map(bad, sample)),
                            pass80=sum(r["pass80"] == "True" for r in sample),
                            pass90=sum(r["pass90"] == "True" for r in sample),
                        )
                    )
    aggregate = index(summary, "route", "arm")
    for route in ("B3", "W50"):
        for arm, ref in PAIRS94:
            z = boots[route, arm, ref]
            require(num(z, "bootstrap") == 2000 and num(z, "groups") == 2915, "bootstrap support")
            bounds = {k: float(z[k]) for k in ("recall_low", "recall_high", "fpr_low", "fpr_high")}
            require(
                all(-1 <= bounds[m + "_low"] <= bounds[m + "_high"] <= 1 for m in ("recall", "fpr")), "bounds"
            )
            for tag in TAGS:
                changes = []
                diff = {}
                for seed in SEEDS:
                    for rep in REPS:
                        a, b = (metrics[seed, arm_id(key, rep), route, tag] for key in (arm, ref))
                        row = shifts[seed, rep, route, arm, ref, tag]
                        require(
                            row["n"] == a["n"] == b["n"]
                            and row["groups"] == a["groups"] == b["groups"]
                            and a["positive"] == b["positive"],
                            "alignment",
                        )
                        for col, up, down, miss in [
                            ("tp", "rescued", "lost", "fn"),
                            ("fp", "added_fp", "fixed_fp", "tn"),
                        ]:
                            require(
                                num(a, col) - num(b, col) == num(row, up) - num(row, down)
                                and 0 <= num(row, up) <= num(b, miss)
                                and 0 <= num(row, down) <= num(b, col),
                                "pair counts",
                            )
                        diff[seed, rep] = num(a, "tp") - num(b, "tp")
                        changes.append(row)
                fields = ("rescued", "lost", "added_fp", "fixed_fp", "rescued_groups", "lost_groups")
                pairs = {key: mean(num(x, key) for x in changes) for key in fields}
                effects.append(
                    dict(
                        route=route,
                        arm=arm,
                        reference=ref,
                        subset=tag,
                        **pairs,
                        delta_tp=mean(diff.values()),
                        delta_fp=mean(num(x, "added_fp") - num(x, "fixed_fp") for x in changes),
                    )
                )
                if tag != "late":
                    continue
                seed_delta = [sum(diff[s, r] for r in REPS) for s in SEEDS]
                rep_delta = [sum(diff[s, r] for s in SEEDS) for r in REPS]
                up = sum(v > 0 for v in seed_delta)
                rose = sum(v > 0 for v in rep_delta)
                positive = bounds["recall_low"] > 0 and up >= 4 and rose >= 2
                negative = (
                    bounds["recall_high"] < 0
                    and sum(v < 0 for v in seed_delta) >= 4
                    and sum(v < 0 for v in rep_delta) >= 2
                )
                a, b = aggregate[route, arm], aggregate[route, ref]
                dv = a["violations"] - b["violations"] * (a["folds"] // b["folds"])
                improved = positive and not a["violating_seeds"] and dv <= 0
                fields = (*COUNTS, *METRICS, "mean_fold_auc")
                contrasts.append(
                    dict(
                        route=route,
                        arm=arm,
                        reference=ref,
                        **pairs,
                        **{"delta_" + key: a[key] - b[key] for key in fields},
                        **bounds,
                        seeds_up=up,
                        repeats_up=rose,
                        delta_violations=dv,
                        stable="up" if positive else "down" if negative else "unclear",
                        screen=improved,
                    )
                )
    support = []
    for arm in MASKS94:
        m = [r for (_, _, a), r in matches.items() if a[:-1] == arm]
        require(len(m) == 75, "match count")
        stats = {k: mean(num(x, k) for x in m) for k in ("capacity", "matched_groups", "missing", "swapped")}
        for j in range(8):
            old, new = (mean(num(r, f"{t}_{j}") for r in m) for t in ("old", "new"))
            support.append(
                dict(arm=arm, label=j // 4, url=CELLS94[j % 4], **stats, old=old, new=new, delta=new - old)
            )
    return {
        "summary": summary,
        "by_repeat": by_rep,
        "strata": strata,
        "contrasts": contrasts,
        "effects": effects,
        "support": support,
    }


def historic():
    out = []
    for folder, route, subset in [
        ("083", "B1", "all"),
        ("083", "B3", "html"),
        ("083", "W50", "all"),
        ("091/base", "B3", "late"),
        ("091/base", "W50", "late"),
    ]:
        root = Path("reports/kaggle-" + folder)
        raw = (root / "metrics.csv").read_bytes()
        require(
            sha256(raw).hexdigest() == read(root / "sha256.json")["files"]["metrics.csv"], "historical data"
        )
        sample = [r for r in records("metrics", root) if r["route"] == route and r["subset"] == subset]
        require(len(sample) == 5 and {r["seed"] for r in sample} == set(SEEDS), "historic support")
        out.append(dict(run=folder, route=route, subset=subset, n=sample[0]["n"], **average(sample)))
    return out


def summary_chart(data):
    """Show identical denominators and separate the historical pilot."""
    points = index(data["summary"], "route", "arm")
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="546" viewBox="0 0 1080 546"',
        ' role="img" aria-labelledby="title desc" font-family="Segoe UI,Arial,sans-serif" fill="#193449">',
        '<title id="title">094 · B3 và W50 trên cùng 3.704 trang thu muộn</title>',
        (
            '<desc id="desc">Recall và FPR cho đối chứng học cũ và bốn cách ghép nhóm. '
            "Đường đứt ở 2% là trần FPR chung.</desc>"
        ),
        '<rect width="1080" height="546" rx="12" fill="#f7fafc"/>',
    ]

    def label(x, y, value, size=15, color="#193449", weight=400, anchor="start"):
        lines.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{value}</text>'
        )

    def bar(x, y, width, h, color):
        lines.append(f'<rect x="{x}" y="{y}" width="{width}" height="{h}" rx="3" fill="{color}"/>')

    def pretty(v):
        return f"{100 * v:.2f}%".replace(".", ",")

    label(32, 42, "094    /    B3 và W50 trên cùng 3.704 trang thu muộn", 25, weight=700)
    label(32, 71, "Trung bình 5 seed. Các phương án thay nhóm dùng 3 lần ghép trên cùng các fold.", 16)
    label(32, 119, "Nhóm học B3", 16, weight=700)
    label(310, 119, "Recall", 16, weight=700)
    label(730, 119, "FPR", 16, weight=700)
    colors = {"B3": "#126086", "W50": "#007463"}
    for j, (route, color) in enumerate(colors.items()):
        bar(875 + 85 * j, 34, 18, 11, color)
        label(900 + 85 * j, 46, route, 16, color, 700)
    max_fpr = max(0.03, max(t["fpr"] for t in points.values()) * 1.15)
    ceiling = round(730 + 0.02 * 244 / max_fpr, 2)
    names = [
        "Chỉ nhóm cũ",
        "Cùng số trang mỗi lớp",
        "Khớp thêm giao thức",
        "Khớp thêm đường dẫn",
        "Khớp cả hai",
    ]
    for i, (name, caption) in enumerate(zip(("OOO", *MASKS94), names, strict=True)):
        y = 148 + i * 63
        label(32, y + 9, caption, 16, weight=600)
        label(32, y + 29, name, 13, "#456177")
        for j, route in enumerate(("B3", "W50")):
            z = points[route, name]
            for key, x, span, limit in [("recall", 310, 322, 1), ("fpr", 730, 244, max_fpr)]:
                top = y + j * 21
                bar(x, top, span, 10, "#e1ebf1")
                width = round(z[key] * span / limit, 2)
                bar(x, top, width, 10, colors[route])
                label(x + span + 8, top + 10, pretty(z[key]), 14, colors[route], 600)
    lines.append(f'<path d="M{ceiling} 136V444" stroke="#a53b0b" stroke-width="1.5" stroke-dasharray="4 4"/>')
    label(ceiling, 119, "Trần 2%", 14, "#a53b0b", 600, "middle")
    label(
        32,
        481,
        "W50 lấy trung bình điểm B1 ROOT và B3. Chưa xác minh đầy đủ ngày thu của dữ liệu học B1.",
        15,
    )
    label(32, 511, "Mốc W50 86,27% Recall trên toàn bộ 10.889 trang thuộc phép đánh giá khác.", 15, "#456177")
    return ("\n".join([*lines, "</svg>"]) + "\n").encode()


def tables():
    rows = comparison_tables(*validate())
    rows["historical"] = historic()
    output = {k + ".csv": as_csv(v) for k, v in rows.items()}
    output["comparison.svg"] = summary_chart(rows)
    return output


def check():
    proof = read(ROOT / "sha256.json")
    cfg = read(ROOT / "config094.json")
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
    print("094 OK | 325 B3 fits, 975 pins, 25 shared held folds, 093 counts reproduced")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--check", action="store_true")
    if cli.parse_args().check:
        check()
    else:
        for name, data in tables().items():
            (ROOT / name).write_bytes(data)
