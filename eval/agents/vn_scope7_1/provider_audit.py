"""Post-hoc offline provider substitution on locked VN7.1 and earlier VN7 inputs.

Reuse the frozen classifier, aliases, threshold and fusion algorithm. Changing the
index here does not change or re-rank any result in the primary evaluation.
"""

import argparse
import json
import math
import runpy
import subprocess
import sys
from collections import defaultdict
from copy import deepcopy
from pathlib import Path

HERE = Path(__file__).resolve().parent
TARGET = HERE / "provider-audit.json"
COHORTS = ("vn_scope7_1", "vn_scope7")
CONFIGS = (
    "google-hybrid",
    "local-hybrid",
    "google-dense",
    "local-dense",
    "rules",
    "bm25",
)


FLOORS = {"google": 0.75, "local": 0.25}
TRIAL = (CONFIGS[0], *(route + "-trial" for route in CONFIGS[:4]))
TRIAL_TARGET = HERE / "provider-floor-replay.json"


class FloorTrial:
    """Shadow ranking only. Recheck the 0.68 implementation on every request.

    Work on a private copy, rejecting stale hints across policies. Delegate
    authorization, revocation and grounding to the unmodified index.
    """

    def __init__(self, index, provider):
        self.base = deepcopy(index)
        self.floor = FLOORS[provider]
        self.base.epoch = (self.base.epoch << 32) + (round(100 * self.floor) << 16)
        self.engine = index.rank.__globals__

    def __getattr__(self, key):
        return getattr(self.base, key)

    def rank(self, text, *, strategy="hybrid", allowed=None):
        reference = self.base.rank(text, strategy=strategy, allowed=allowed)
        if strategy not in ("hybrid", "dense") or reference.status not in (
            "HINT",
            "MISS",
        ):
            return reference
        pool = {
            k
            for k, topic in self.base.topic.items()
            if k not in self.base.revoked and (allowed is None or topic in allowed)
        }
        if not pool:
            return reference
        weights = self.base._project(text)
        total = sum(weights.values())
        scores = (
            {
                k: math.fsum(self.base.matrix[q][k] * w for q, w in weights.items())
                / total
                for k in pool
            }
            if weights
            else {}
        )
        word = defaultdict(float)
        if strategy == "hybrid":
            for term in sorted(set(self.engine["terms"](text))):
                for key, value in self.base.postings.get(term, {}).items():
                    if key in pool:
                        word[key] += value
        order = self.engine["_order"]
        sparse = order(word)[:10]

        def build(floor):
            dense = order({k: v for k, v in scores.items() if v >= floor})[:10]
            fused = defaultdict(float)
            for source in (sparse, dense):
                for i, key in enumerate(source, 1):
                    fused[key] += 1 / (self.engine["RRF"] + i)
            top = tuple(order(fused)[:5])
            return type(reference)(
                "HINT" if top else "MISS",
                top,
                tuple(sparse[:5]),
                tuple(dense[:5]),
                tuple(sorted(weights)),
                self.base.epoch,
            )

        if build(0.68) != reference:
            raise ValueError("frozen ranking drift")
        return build(self.floor)


def select(agent, provider):
    prior = agent["V"]["B"]
    demo = runpy.run_path(str(prior["PREV"] / "provider_demo.py"))
    index = prior["extend"](demo["select"](provider))
    default = agent["INDEX"]
    if index.aliases != default.aliases or index.topic != default.topic:
        raise ValueError("provider changed the corpus")
    same = provider == "google"
    if (default.matrix == index.matrix) != same or (
        default.epoch == index.epoch
    ) != same:
        raise ValueError("provider selection mismatch")
    return index


def worker(name):
    agent = runpy.run_path(str(HERE / "agent.py"))
    if name in ("rules", "bm25"):
        index, route = agent["INDEX"], "rules" if name == "rules" else "sparse"
    else:
        provider, route = name.removesuffix("-trial").split("-")
        index = select(agent, provider)
        if name.endswith("-trial"):
            index = FloorTrial(index, provider)
    sys.addaudithook(agent["M"]["boundary"])
    for turns in json.loads(sys.stdin.buffer.read()):
        if (
            not isinstance(turns, list)
            or not turns
            or not all(isinstance(t, str) for t in turns)
        ):
            raise ValueError("only nonempty lists of text")
        bot = agent["Agent"](route, index=index)
        for text in turns:
            out = bot.step(text)
            print(
                json.dumps([out, bot.trace], ensure_ascii=True, separators=(",", ":"))
            )


def infer(name, rows):
    data = json.dumps([row["turns"] for row in rows])
    proc = subprocess.run(
        [sys.executable, "-I", "-S", str(HERE / "provider_audit.py"), "--worker", name],
        input=data,
        text=True,
        capture_output=True,
        timeout=420,
        check=True,
    )
    output = list(map(json.loads, proc.stdout.splitlines()))
    if len(output) != sum(len(row["turns"]) for row in rows):
        raise ValueError("missing predictions")
    return iter(output)


def summarize(c, pairs, preds, traces, reference):
    check = c["check"]
    helper = c["V4"]["helpers"]()
    metrics, _, errors, _, obligations = c["C"]["score_one"](pairs, preds, helper)
    first = c["M"]["retrieval"](pairs, traces)
    groups = c["TOPICS"]
    focus = c["M"]["FOCUS_CODES"]
    n_open = n_true = n_neg = 0
    negative = dict.fromkeys(
        ("top", "eligible", "grounded", "used", "answered_with_priority"), 0
    )
    for left, _ in pairs.values():
        rid = left["id"]
        t = traces[rid][0]
        if left["group"] in groups:
            n_open += 1
            n_true += int(
                bool(t["top"]) and t["top"][0] in left["expected"][0]["facts"]
            )
        else:
            n_neg += 1
            for field in ("top", "eligible", "grounded", "used"):
                negative[field] += bool(set(t[field]) & focus)
            negative["answered_with_priority"] += bool(
                set(preds[rid][0]["facts"]) & focus
            )
    check(negative["top"] == first["negative_candidates"][0], "wrong controls")
    per_turn = [(rid, i) for rid, rows in preds.items() for i in range(len(rows))]
    for rid, i in per_turn:
        t = traces[rid][i]
        check(
            set(t["used"]) <= set(t["grounded"]) <= set(t["eligible"]) <= set(t["top"]),
            "invalid scope",
        )
        check(set(t["used"]) <= set(preds[rid][i]["facts"]), "invalid used states")
    diff = {"output": sum(preds[r][i] != reference[0][r][i] for r, i in per_turn)}
    diff.update(
        {
            key: sum(traces[r][i][key] != reference[1][r][i][key] for r, i in per_turn)
            for key in ("top", "eligible", "grounded", "used")
        }
    )
    return (
        {
            "n": len(per_turn),
            "vs_google_hybrid": diff,
            "priority_opening_first_unfiltered": [n_true, n_open],
            "retrieval": first,
            "outside_priority_openings": n_neg,
            "priority_hits_outside_topic": negative,
            "both_final": metrics["both_final"],
            "joint_context_action": metrics["joint_context_action"],
            "false_attribution": metrics["false_attribution"],
        },
        errors,
        obligations,
    )


def run(trial=False):
    c = runpy.run_path(str(HERE / "compare.py"))
    load, check = c["load"], c["check"]
    for filename in ("freeze.json", "data.lock.json"):
        c["SEAL"]["verify"](filename)
    batches = {p: load(HERE.parent / p / "input.json") for p in COHORTS}
    stream = [row for rows in batches.values() for row in rows]
    for batch in batches.values():
        c["V4"]["helpers"]()["E"]["validate_input"](batch)
    table = {p: {} for p in COHORTS}
    if trial:
        data = load(HERE / "profile-calibration.json")["providers"]
        check(
            {k: v["development"]["exploratory"]["floor"] for k, v in data.items()}
            == FLOORS,
            "floor drift",
        )
    for config in TRIAL if trial else CONFIGS:
        outputs = infer(config, stream)
        for name, rows in batches.items():
            preds, traces = {}, {}
            for row in rows:
                sequence = [next(outputs) for _ in row["turns"]]
                preds[row["id"]] = [item[0] for item in sequence]
                traces[row["id"]] = [item[1] for item in sequence]
            table[name][config] = preds, traces
        check(next(outputs, None) is None, "extra outputs")
    for filename in ("freeze.json", "data.lock.json"):
        c["SEAL"]["verify"](filename)
    results = load(HERE / "results.json")
    report = {}
    for name, rows in batches.items():
        new = name == COHORTS[0]
        audit = c["SEAL"]["audit"] if new else c["C"]["SEAL"]["validate"]
        pairs, _ = audit(rows, load(HERE.parent / name / "oracle.json"))
        by_route = {}
        for config, (preds, traces) in table[name].items():
            summary, errors, obligations = summarize(
                c, pairs, preds, traces, table[name][CONFIGS[0]]
            )
            if config == "local-hybrid" and not trial:
                baseline = table[name]["bm25"][1]
                check(
                    all(
                        not t["dense"] and t["top"] == b["top"]
                        for rid, seq in traces.items()
                        for t, b in zip(seq, baseline[rid], strict=True)
                    ),
                    "local stock index contributed unexpectedly",
                )
            if new:
                summary["both_interventions_and_recaps"] = [
                    sum(
                        c["both_edits"](p, errors, obligations) for p in pairs.values()
                    ),
                    len(pairs),
                ]
                primary = {
                    "google-hybrid": "VN71",
                    "google-dense": "gemini",
                    "rules": "rules",
                    "bm25": "bm25",
                }.get(config)
                if primary:
                    check(
                        summary["retrieval"] == results["retrieval"][primary]["top"],
                        "retrieval drift",
                    )
                    check(
                        summary["both_interventions_and_recaps"]
                        == results["revisions"][primary]["all/both_branches"],
                        "primary drift",
                    )
                    if primary != "VN71":
                        check(
                            summary["vs_google_hybrid"]["output"]
                            == results["ablation"][primary]["changed_turns"],
                            "output drift",
                        )
            by_route[config] = summary
        report[name] = by_route
    return {
        "type": "POST_HOC_OFFLINE_ONLY",
        "frozen_version": "VN-SCOPE-7.1",
        "prior_cohort": "vn_scope7",
        **({"experimental_floors": FLOORS} if trial else {"fixed_dense_floor": 0.68}),
        "snapshot": load(
            HERE.parents[2]
            / "docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope6/provider.json"
        ),
        "cohorts": report,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--write", action="store_true")
    group.add_argument("--worker", choices=CONFIGS + TRIAL[1:])
    parser.add_argument("--trial", action="store_true")
    args = parser.parse_args()
    if args.worker:
        worker(args.worker)
    else:
        target = TRIAL_TARGET if args.trial else TARGET
        report = run(args.trial)
        if args.write:
            with target.open("x", encoding="utf8", newline="\n") as fp:
                fp.write(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
        if json.loads(target.read_text(encoding="utf8")) != report:
            raise ValueError("provider audit drift")
        for name, by_route in report["cohorts"].items():
            for k, x in by_route.items():
                print(
                    name,
                    k,
                    x["retrieval"]["priority_first"],
                    x["retrieval"]["hit5"],
                    x["vs_google_hybrid"]["output"],
                )
