"""VI-A breakdown for offline SITE. Reconcile every count with the sealed replays."""

import argparse
import json
import random
import runpy
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
SCOPE = runpy.run_path(str(HERE / "check_site_scope.py"))
CHECK, LAB, REVIEW, require = (SCOPE[k] for k in ("CHECK", "LAB", "REVIEW", "require"))
TARGET = HERE / "site-metrics.json"
SEED = 7471
DRAWS = 4000


def ratio(n, d):
    return round(n / d, 6) if d else None


def classify(oracle, score, codebook):
    support = Counter(c for r in oracle.values() for c in r["propose"])
    missing, extra = Counter(), Counter()
    mismatches = set()
    by_topic = defaultdict(list)
    for wrong in score["mismatches"]:
        uid = wrong["id"]
        require(uid not in mismatches and uid in oracle, "invalid case")
        row = oracle[uid]
        absent = set(wrong["missing"])
        added = set(wrong["extra"])
        require(
            row["group"] == wrong["expected_group"]
            and absent <= set(row["propose"])
            and not added.intersection(row["propose"])
            and added <= codebook,
            "invalid discrepancy",
        )
        missing.update(absent)
        extra.update(added)
        mismatches.add(uid)
    for uid, item in oracle.items():
        by_topic[item["group"]].append(int(uid not in mismatches))
    require(support.keys() <= codebook, "unknown code")
    tp_total = fp_total = fn_total = 0
    per_code = {}
    for code in sorted(codebook):
        tp = support[code] - missing[code]
        fp, fn = extra[code], missing[code]
        tp_total += tp
        fp_total += fp
        fn_total += fn
        if tp or fp or fn:
            per_code[code] = {
                "tp": tp,
                "fp": fp,
                "fn": fn,
                "precision": ratio(tp, tp + fp),
                "recall": ratio(tp, tp + fn),
            }
    metrics = score["metrics"]
    all_counts = metrics["ALL"]
    for topic, hits in by_topic.items():
        require(
            (len(hits), sum(hits))
            == (metrics[topic]["n"], metrics[topic]["exact_with_topic"]),
            "topic count",
        )
    expected = [all_counts[k] for k in ("tp", "fp", "fn", "n", "exact_with_topic")]
    actual = [tp_total, fp_total, fn_total, len(oracle), len(oracle) - len(mismatches)]
    require(expected == actual, "totals disagree")

    def macro(key):
        valid = [v[key] for v in per_code.values() if v[key] is not None]
        return {"n": len(valid), "rate": round(mean(valid), 6) if valid else None}

    return {
        "strict_correct": actual[-1],
        "n": len(oracle),
        "micro_strict": ratio(actual[-1], len(oracle)),
        "macro_strict_by_topic": round(
            mean(mean(hits) for hits in by_topic.values()), 6
        ),
        "micro_precision": ratio(tp_total, tp_total + fp_total),
        "micro_recall": ratio(tp_total, tp_total + fn_total),
        "macro_precision_by_code": macro("precision"),
        "macro_recall_by_code": macro("recall"),
        "codes_without_support_or_prediction": len(codebook) - len(per_code),
        "codes": per_code,
    }


def paired_scenes(rows, base, trial):
    fail_a = {r["id"] for r in base["mismatches"]}
    fail_b = {r["id"] for r in trial["mismatches"]}
    clusters = defaultdict(list)
    for r in rows:
        clusters[r["scene"]].append(int(r["id"] in fail_a) - int(r["id"] in fail_b))
    units = [(sum(items), len(items)) for items in clusters.values()]
    rng = random.Random(SEED)
    deltas = []
    for _ in range(DRAWS):
        subset = rng.choices(units, k=len(units))
        deltas.append(sum(x for x, _ in subset) / sum(n for _, n in subset))
    deltas.sort()
    return {
        "scenes": len(units),
        "wins": len(fail_a - fail_b),
        "losses": len(fail_b - fail_a),
        "delta": ratio(len(fail_a) - len(fail_b), len(rows)),
        "resampled_95": [
            round(deltas[i], 6) for i in (DRAWS // 40, DRAWS - DRAWS // 40 - 1)
        ],
    }


def run():
    SCOPE["verify"]()
    reports = [
        LAB["read"](HERE / name)
        for name in ("site-lab.json", "site-review.json", "site-scope.json")
    ]
    _, second, last = reports
    bank = LAB["compile_bank"]()
    initial = LAB["read"](CHECK["EVAL"] / "vi-site-inputs.json")["items"]
    truth = {
        x["id"]: x for x in LAB["read"](CHECK["EVAL"] / "vi-site-oracle.json")["items"]
    }
    more, labels = REVIEW["extra"](bank)
    focus, answers = SCOPE["priority"](bank, more)
    codebook = set(bank[2])
    result = {
        "decision": "HOLD",
        "seed": SEED,
        "draws": DRAWS,
        "unit": "scene",
        "review": "NO_HUMAN_SCORES",
        "n_codes": len(codebook),
        "panels": {},
    }
    for name, rows, oracle, variants in (
        (
            "public_156",
            initial,
            truth,
            {
                k.removesuffix("_inferred"): v
                for r in reports
                for k, v in r["tests"].items()
                if k.endswith("_inferred")
            },
        ),
        ("followup_48", more, labels, {**second["fresh_48"], **last["development_48"]}),
        ("priority_36", focus, answers, last["post_lock_36"]),
    ):
        require(
            set(variants) == {"lexicon", "expanded", "review", "scope"},
            "missing variants",
        )
        details = {k: classify(oracle, v, codebook) for k, v in variants.items()}
        result["panels"][name] = {
            "stages": details,
            "scope_minus_review": paired_scenes(
                rows, variants["review"], variants["scope"]
            ),
        }
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    result = run()
    if args.write:
        with TARGET.open("x", encoding="utf8", newline="\n") as stream:
            stream.write(json.dumps(result, indent=2) + "\n")
    require(result == LAB["read"](TARGET), "VI-A results changed")
    for name, panel in result["panels"].items():
        print(name, panel["scope_minus_review"])
        print({k: v for k, v in panel["stages"]["scope"].items() if k != "codes"})
