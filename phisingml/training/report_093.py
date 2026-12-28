"""Reconcile 093 aggregate outputs, pinned decisions and the 091 control offline."""

import argparse
import ast
import csv
import io
import json
import math
from hashlib import sha256
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

from .history_082 import check_folds, read, require, validate_files
from .leakage_guard import ROLES
from .stage_093 import build
from .temporal_093 import ARMS, PAIRS

ROOT = Path("reports/kaggle-093")
SEEDS = ("47", "147", "247", "347", "447")
COUNTS = ("tp", "fp", "tn", "fn")
METRICS = ("recall", "fpr", "precision", "macro_f1", "ap", "auc", "brier", "ece")


def records(name, root=ROOT):
    with (root / (name + ".csv")).open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def index(rows, *cols):
    data = {tuple(r[key] for key in cols): r for r in rows}
    require(len(rows) == len(data), "duplicate rows")
    return data


def as_csv(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode()


def audit_roles(blocks):
    """Only the intended roles may differ in the matched factorial comparison."""
    base = blocks["OOO"]
    for name in ARMS:
        for j, role in enumerate(ROLES):
            ref = base[role]
            row = blocks[name][role]
            n, ng = int(row["n"]), int(row["groups"])
            added, units = int(row["late_rows"]), int(row["late_groups"])
            require(0 <= units <= min(ng, added) and added <= n and ng <= n, "invalid support")
            if name in ARMS[:8] or j > 0:
                require(all(row[k] == ref[k] for k in ("n", "positive", "groups")), "cohort sizes")
                changed = j < 3 and name in ARMS[:8] and name[j] == "M"
                source = blocks["MMM"][role] if changed else ref
                require(
                    all(row[k] == source[k] for k in ("order_sha", "groups_sha256", "members_sha256")),
                    "wrong role changed",
                )
                if j == 3:
                    require(added == n and units == ng, "early target")
                elif changed:
                    require(0 < units <= ng // 4 and 0 < int(row["late_positive"]) < added, "donor support")
                else:
                    require(added == 0, "unplanned donor")
    small, big, mix = (blocks[k]["learn"] for k in ("SMALL", "PLUS", "MOO"))
    for k, add in [("n", "late_rows"), ("positive", "late_positive"), ("groups", "late_groups")]:
        n, extra = int(base["learn"][k]), int(mix[add])
        require(
            int(small[k]) == n - extra and int(big[k]) == n + extra and int(big[add]) == extra,
            "size controls",
        )


def validate_counts(row):
    tp, fp, tn, fn = (int(row[k]) for k in COUNTS)
    require(
        min(tp, fp, tn, fn) >= 0
        and tp + fp + tn + fn == int(row["n"])
        and tp + fn == int(row["positive"])
        and fp + tn == int(row["negative"]),
        "confusion",
    )
    if tp + fn and fp + tn:
        for rate in (80, 90):
            passed = 100 * tp >= rate * (tp + fn) and 50 * fp < fp + tn
            require(row["pass" + str(rate)] == str(passed), "incorrect gate")
    for metric, a, b in (("recall", tp, tp + fn), ("fpr", fp, fp + tn), ("precision", tp, tp + fp)):
        require(
            math.isclose(float(row[metric]), a / b, abs_tol=1e-12) if b else not row[metric],
            "metric " + metric,
        )


def audit_log(old, sealed, folds):
    """Match each pre-scoring lock in stdout to the corresponding decision."""
    log = [v["data"].strip() for v in read(ROOT / "kaggle-log.json") if v["stream_name"] == "stdout"]
    require(any("DONE 093" in s for s in log) and "SMOKE CPU OK" in log, "incomplete log")
    proofs, locks = set(), set()
    for line in log:
        if line.startswith("ROLE PROOF "):
            _, _, seed, used, actual, prior = line.split()
            require(
                used == "9931"
                and seed not in proofs
                and actual == prior == old[seed, "held"]["split_sha256"],
                "091 role proof",
            )
            proofs.add(seed)
        elif line.startswith("LOCK BEFORE HELD "):
            _, _, _, seed, k, values = line.split(maxsplit=5)
            require(seed in proofs and (seed, k) not in locks, "lock order")
            locks.add((seed, k))
            block = ast.literal_eval(values)
            require(set(block) == set(ARMS), "log arms")
            for arm, (threshold, pin) in block.items():
                require(
                    pin == sealed[int(seed), int(k), arm]["pin"]
                    and threshold == float(folds[seed, k, arm, "held"]["threshold"]),
                    "log decision",
                )
    require(len(locks) == 25 and proofs == set(SEEDS), "log coverage")


def validate_run():
    check_folds(ROOT)
    cfg = read(ROOT / "config093.json")
    require(
        (cfg["pins"], cfg["fits"], cfg["calibration_fits"], cfg["held"], cfg["positive"])
        == (250, 100, 150, 3704, 1365),
        "run incomplete",
    )
    prior = read(Path("reports/kaggle-091/config.json"))
    for key in ("revision", "split_hash", "cat_params", "platt", "seeds", "budget_per_mille", "device"):
        require(prior[key] == cfg[key], "changed " + key)
    pins = read(ROOT / "cuts.json")
    trace = [json.loads(line) for line in (ROOT / "pins.jsonl").read_bytes().splitlines()]
    sealed = index(trace, "seed", "fold", "arm")
    require(set(pins) == {r["pin"] for r in trace} and len(pins) == len(trace) == 250, "locks")
    history = records("history")
    fits = index(history, "seed", "fold", "learn_sha")
    cal = index(records("calibration"), "seed", "fold", "learn_sha", "cal_sha")
    losses = index(records("loss"), "seed", "fold", "arm", "iteration")
    require((len(fits), len(cal), len(losses)) == (100, 150, 18000), "fit trajectory")
    for row in history:
        key = row["seed"], row["fold"], row["arm"]
        for i in range(1, 181):
            value = float(losses[key + (str(i),)]["loss"])
            require(math.isfinite(value) and value > 0, "loss")
            if i in (1, 60, 120, 180):
                require(value == float(row["loss_" + str(i)]), "loss checkpoint")
    roles = index(records("roles"), "seed", "fold", "arm", "role")
    for row in roles.values():
        # Empty held counts force nullable integer columns to CSV floats on Kaggle.
        for field in ("positive", "late_positive"):
            row[field] = row[field].removesuffix(".0")
            if row["role"] == "held":
                require(not row[field], "premature target counts")
            else:
                require(row[field].isdecimal(), "non-integer label count")
    folds = index(records("folds"), "seed", "fold", "arm", "part")
    require(len(roles) == 1000 and len(folds) == 500, "role counts")
    metrics = index(records("metrics"), "seed", "arm", "subset")
    old = index(
        [r for r in records("folds", Path("reports/kaggle-091/forward")) if r["arm"] == "base"],
        "seed",
        "part",
    )
    audit_log(old, sealed, folds)
    for row in [*folds.values(), *metrics.values()]:
        validate_counts(row)
    for seed in SEEDS:
        for k in map(str, range(1, 6)):
            cells = {arm: {role: roles[seed, k, arm, role] for role in ROLES} for arm in ARMS}
            audit_roles(cells)
            for arm, cell in cells.items():
                pin = sealed[int(seed), int(k), arm]["pin"]
                entry = pins[pin]
                for key, row in cell.items():
                    ref = entry["split"]["roles"][key]
                    require(all(str(v) == row[field] for field, v in ref.items()), "role hash")
                learn_key = (seed, k, cell["learn"]["order_sha"])
                tree = fits[learn_key]
                model = cal[learn_key + (cell["cal"]["order_sha"],)]
                require(float(model["slope"]) > 0 and int(model["iterations"]) < 2000, "calibrator")
                for part in ("held", "tune"):
                    row = folds[seed, k, arm, part]
                    require(
                        row["cut_sha256"] == pin
                        and row["model_sha"] == tree["model_sha"]
                        and row["calibration_sha"] == model["calibration_sha"]
                        and row["n"] == cell[part]["n"],
                        "different trajectory",
                    )
                    if part == "tune":
                        require(
                            int(row["fp"]) <= int(row["tune_cap"]) == (int(row["negative"]) * 15 - 1) // 1000,
                            "tune budget",
                        )
                        if arm == "OOO":
                            require(all(row[c] == old[seed, part][c] for c in COUNTS), "091 tune mismatch")
        for arm in ARMS:
            held = [folds[seed, str(k), arm, "held"] for k in range(1, 6)]
            result = metrics[seed, arm, "late"]
            require((int(result["n"]), int(result["positive"])) == (3704, 1365), "target")
            for c in COUNTS:
                require(sum(int(x[c]) for x in held) == int(result[c]), "held coverage")
                if arm == "OOO":
                    require(result[c] == old[seed, "held"][c], "091 held mismatch")
            for tags in [("en", "other", "unknown"), ("http_root", "http_path", "https_root", "https_path")]:
                for c in COUNTS:
                    require(
                        sum(int(metrics[seed, arm, s][c]) for s in tags if (seed, arm, s) in metrics)
                        == int(result[c]),
                        "incomplete strata",
                    )
    return metrics, folds, roles


def contrast_chart(rows):
    """Render the five pre-specified comparisons. All deltas are percentage points."""
    lookup = index(rows, "arm", "reference")
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1050" height="468" viewBox="0 0 1050 468"',
        ' role="img" aria-labelledby="title desc" font-family="Segoe UI,Arial,sans-serif" fill="#182f46">',
        '<title id="title">Lượt 093 · Thay đổi Recall của B3 trên 3.704 trang thu muộn</title>',
        (
            '<desc id="desc">Đo theo điểm phần trăm. Thanh ngang là khoảng bootstrap 95% theo nhóm. '
            "Thay nhóm cùng cỡ tăng 2,95 điểm. Thêm nhóm muộn tăng 6,05 điểm. Chỉ đổi tune làm tăng số fold vi phạm.</desc>"
        ),
        '<rect width="1050" height="468" rx="12" fill="#f8fafc"/>',
    ]

    def label(x, y, s, size=15, anchor="start", color="#182f46", weight=400):
        lines.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{color}">{s}</text>'
        )

    def fmt(v):
        return "0,00" if v == 0 else f"{v * 100:+.2f}".replace(".", ",")

    def px(v):
        return round(405 + v * 3450, 2)

    label(28, 38, "Lượt 093    /    B3 trên 3.704 trang thu muộn", 24, weight=700)
    label(
        28,
        65,
        "Chênh lệch so với đối chứng, tính theo điểm phần trăm. Thanh ngang biểu diễn khoảng bootstrap 95% theo nhóm.",
        15,
        color="#465a6f",
    )
    label(28, 103, "Phép so sánh", 15, weight=600)
    for x, title in [(545, "Δ Recall"), (818, "Δ FPR"), (951, "Fold FPR ≥ 2%")]:
        label(x, 103, title, 15, "middle", weight=600)
    for t in (-2, 0, 2, 4, 6, 8, 10):
        x = px(t / 100)
        stroke = "#687f95" if not t else "#dce5ed"
        lines.append(f'<path d="M{x} 126V398" stroke="{stroke}"/>')
        label(x, 121, str(t), 12, "middle", "#465a6f")
    tests = [
        ("MOO", "OOO", "Thay nhóm học cùng cỡ"),
        ("OOO", "SMALL", "Thêm nhóm cũ"),
        ("PLUS", "OOO", "Thêm nhóm muộn"),
        ("OMO", "OOO", "Chỉ đổi hiệu chuẩn"),
        ("OOM", "OOO", "Chỉ đổi tập chọn ngưỡng"),
    ]
    for i, (a, b, title) in enumerate(tests):
        row = lookup[a, b]
        y = 151 + i * 54
        color = "#006b66" if row["screen"] else "#864609"
        label(28, y - 1, title, 16, weight=600)
        label(28, y + 18, f"{a} − {b}", 13, color="#465a6f")
        left, right, mid = [px(row[k]) for k in ("recall_low", "recall_high", "delta_recall")]
        lines.append(
            f'<path d="M{left} {y}H{right}" stroke="{color}" stroke-width="4" stroke-linecap="round"/>'
        )
        lines.append(f'<circle cx="{mid}" cy="{y}" r="6" fill="{color}" stroke="white"/>')
        label(mid, y - 10, fmt(row["delta_recall"]), 14, "middle", color, 700)
        label(818, y + 5, fmt(row["delta_fpr"]), 16, "middle")
        label(951, y + 5, f"{row['delta_violations']:+d}" if row["delta_violations"] else "0", 16, "middle")
    label(
        28,
        427,
        "Xanh đậm = đạt tiêu chí nghiên cứu. Nâu = chưa đạt. Cột cuối là thay đổi số fold vi phạm trong 25 fold.",
        15,
        color="#465a6f",
    )
    label(
        28,
        451,
        "Chỉ OOO và SMALL dùng toàn bộ dữ liệu trước mốc 01/06/2025 để học, hiệu chuẩn và chọn ngưỡng.",
        15,
        color="#465a6f",
    )
    return ("\n".join(lines + ["</svg>"]) + "\n").encode()


def tables():
    metrics, folds, roles = validate_run()
    delta = index(records("changes"), "seed", "arm", "reference", "subset")
    boot = index(records("bootstrap"), "arm", "reference")
    require(set(boot) == set(PAIRS), "contrast coverage")
    summary, contrasts, support, slices = [], [], [], []
    tags = sorted({k[2] for k in metrics})
    for arm in ARMS:
        pooled = [metrics[seed, arm, "late"] for seed in SEEDS]
        held = [row for (_, _, a, part), row in folds.items() if a == arm and part == "held"]
        summary.append(
            dict(
                arm=arm,
                route="B3",
                subset="late",
                n=3704,
                positive=1365,
                negative=2339,
                **{c: mean(float(r[c]) for r in pooled) for c in COUNTS + METRICS},
                mean_fold_auc=mean(float(r["auc"]) for r in held),
                mean_fold_ap=mean(float(r["ap"]) for r in held),
                violations=sum(50 * int(r["fp"]) >= int(r["negative"]) for r in held),
                seeds_under_2=sum(50 * int(r["fp"]) < int(r["negative"]) for r in pooled),
                pass80=sum(r["pass80"] == "True" for r in pooled),
                pass90=sum(r["pass90"] == "True" for r in pooled),
            )
        )
        for role in ROLES[:3]:
            z = [row for (_, _, a, who), row in roles.items() if arm == a and who == role]
            support.append(
                dict(
                    arm=arm,
                    role=role,
                    **{
                        c: mean(int(r[c]) for r in z)
                        for c in ("n", "groups", "positive", "late_rows", "late_groups", "late_positive")
                    },
                    late_min=min(int(r["late_rows"]) for r in z),
                    late_max=max(int(r["late_rows"]) for r in z),
                )
            )
    byarm = {r["arm"]: r for r in summary}
    for name, left in PAIRS:
        a, b = byarm[name], byarm[left]
        bounds = boot[name, left]
        require(int(bounds["bootstrap"]) == 2000 and int(bounds["groups"]) == 2915, "bootstrap count")
        for tag in tags:
            cases = []
            for seed in SEEDS:
                new, old = (metrics[seed, k, tag] for k in (name, left))
                x = delta[seed, name, left, tag]
                require(
                    new["n"] == old["n"] == x["n"]
                    and new["groups"] == old["groups"] == x["groups"]
                    and new["positive"] == old["positive"]
                    and new["negative"] == old["negative"],
                    "target alignment",
                )
                for k, up, down in [("tp", "rescued", "lost"), ("fp", "added_fp", "fixed_fp")]:
                    require(int(new[k]) - int(old[k]) == int(x[up]) - int(x[down]), "paired decisions")
                require(
                    int(x["rescued"]) <= int(old["fn"])
                    and int(x["lost"]) <= int(old["tp"])
                    and int(x["added_fp"]) <= int(old["tn"])
                    and int(x["fixed_fp"]) <= int(old["fp"]),
                    "impossible paired changes",
                )
                cases.append(x)
            d = {
                k: mean(int(r[k]) for r in cases)
                for k in ("rescued", "lost", "added_fp", "fixed_fp", "rescued_groups", "lost_groups")
            }
            slices.append(
                dict(
                    arm=name,
                    reference=left,
                    subset=tag,
                    n=new["n"],
                    positive=new["positive"],
                    negative=new["negative"],
                    groups=new["groups"],
                    **d,
                )
            )
            if tag == "late":
                wins = sum(int(r["rescued"]) > int(r["lost"]) for r in cases)
                interval = {k: float(bounds[k]) for k in ("recall_low", "recall_high", "fpr_low", "fpr_high")}
                screen = (
                    interval["recall_low"] > 0
                    and wins >= 4
                    and a["seeds_under_2"] == 5
                    and a["violations"] <= b["violations"]
                )
                contrasts.append(
                    dict(
                        arm=name,
                        reference=left,
                        up_seeds=wins,
                        **d,
                        **{
                            "delta_" + k: a[k] - b[k]
                            for k in (
                                "tp",
                                "fp",
                                "recall",
                                "fpr",
                                "mean_fold_auc",
                                "mean_fold_ap",
                                "brier",
                                "ece",
                                "violations",
                            )
                        },
                        **interval,
                        screen=screen,
                    )
                )
    result = {
        name + ".csv": as_csv(rows)
        for name, rows in [
            ("summary", summary),
            ("contrasts", contrasts),
            ("support", support),
            ("slices", slices),
        ]
    }
    result["effects.svg"] = contrast_chart(contrasts)
    return result


def check():
    cfg = read(ROOT / "config093.json")
    proof = read(ROOT / "sha256.json")
    expected = {
        p.name for p in ROOT.iterdir() if p.is_file() and p.name not in ("sha256.json", ".gitattributes")
    }
    require(proof["private"] and proof["version"] >= 2 and proof["commit"] == cfg["commit"], "metadata")
    require(expected == set(proof["files"]) and validate_files(ROOT) == len(expected), "file hashes")
    for key, content in tables().items():
        require((ROOT / key).read_bytes() == content, "aggregate drift")
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "job"
        build(path, cfg["commit"])
        src = (path / "train.py").read_bytes()
        require(
            sha256(src).hexdigest() == proof["script_lf"]
            and proof["pull_windows"]
            in (proof["script_lf"], sha256(src.replace(b"\n", b"\r\n")).hexdigest()),
            "script",
        )
    print("093 OK | 100 B3 fits | 150 calibrations | 250 cuts | 091 control reproduced")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        check()
    else:
        for filename, content in tables().items():
            (ROOT / filename).write_bytes(content)
