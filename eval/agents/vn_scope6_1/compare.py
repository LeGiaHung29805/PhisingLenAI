"""Predict with VN5.1, VN6, VN6.1 and controls before opening labels for scoring."""

import argparse
import json
import runpy
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V5 = HERE.parent / "vn_scope5"
M = runpy.run_path(str(V5 / "compare.py"))
SEAL = runpy.run_path(str(HERE / "seal.py"))
V4 = M["V4"]
load, read, check = (M[k] for k in ("load", "read", "check"))
ROUTES = {"VN61": "hybrid", "rules": "rules", "bm25": "sparse", "gemini": "dense"}
MODELS = ("VN51", "VN6", "VN61")
LAST = runpy.run_path(str(HERE.parent / "vn_scope6/compare.py"))
OLD = runpy.run_path(str(HERE.parent / "vn_scope5_1/compare.py"))
TOPICS = M["TOPICS"]


def predict(rows, strategy, reset=False, *, local=False):
    stream = []
    for row in rows:
        for i, text in enumerate(row["turns"]):
            if i == 0 or reset:
                stream.append("null")
            stream.append(json.dumps(text))
    proc = subprocess.run(
        [
            sys.executable,
            "-I",
            "-S",
            str(HERE / "agent.py"),
            strategy,
            "--trace",
            *(["--local-control"] if local else []),
        ],
        input="\n".join(stream) + "\n",
        text=True,
        capture_output=True,
        check=False,
        timeout=120,
    )
    check(proc.returncode == 0, "isolated child failed: " + proc.stderr[:1000])
    lines = proc.stdout.splitlines()
    check(
        len(lines) == sum(len(row["turns"]) for row in rows), "incomplete predictions"
    )
    records = iter(map(json.loads, lines))
    replies, traces = {}, {}
    for row in rows:
        rid = row["id"]
        replies[rid], traces[rid] = [], []
        for _ in row["turns"]:
            p, trace = next(records)
            check(
                set(trace)
                == {
                    "top",
                    "dense",
                    "sparse",
                    "eligible",
                    "grounded",
                    "used",
                    "profiles",
                    "status",
                },
                "trace",
            )
            check(
                set(trace["used"])
                <= set(trace["grounded"])
                <= set(trace["eligible"])
                <= set(trace["top"]),
                "unbound action",
            )
            check(set(trace["used"]) <= set(p["facts"]), "unused feature in trace")
            replies[rid].append(p)
            traces[rid].append(trace)
    return replies, traces


score_one = LAST["score_one"]
delta = LAST["delta"]
revision_scores = LAST["revision_scores"]


def score(rows, pairs, audit, helper, preds, traces):
    result = {
        "decision": "HOLD",
        "overlap": audit,
        "metrics": {},
        "retrieval": {},
        "revisions": {},
        "sources": {},
        "paired": {},
        "ablation": {},
    }
    hits, errors, obligations = {}, {}, {}
    for name, pred in preds.items():
        metric, hits[name], errors[name], source, obligations[name] = score_one(
            pairs, pred, helper
        )
        result["metrics"][name] = metric
        result["revisions"][name] = revision_scores(
            pairs, pred, errors[name], obligations[name]
        )
        result["sources"][name] = source
        if name in traces:
            result["retrieval"][name] = {
                key: M["retrieval"](pairs, traces[name], stage)
                for key, stage in (
                    ("unfiltered", "top"),
                    ("gated", "eligible"),
                    ("grounded", "grounded"),
                )
            }
    for name in ("VN51", "VN6"):
        result["paired"][name] = delta(pairs, hits[name], hits["VN61"])
    for name in ("rules", "bm25", "gemini", "local"):
        diff = delta(pairs, hits[name], hits["VN61"])
        result["ablation"][name] = {
            "hybrid_gained": diff["gains"],
            "hybrid_lost": diff["losses"],
            "changed_top": sum(
                a["top"] != b["top"]
                for rid in traces[name]
                for a, b in zip(traces[name][rid], traces["VN61"][rid], strict=True)
            ),
            "changed_dense": sum(
                a["dense"] != b["dense"]
                for rid in traces[name]
                for a, b in zip(traces[name][rid], traces["VN61"][rid], strict=True)
            ),
            "changed_turns": sum(
                x != y
                for rid in preds[name]
                for x, y in zip(preds[name][rid], preds["VN61"][rid], strict=True)
            ),
        }
    # Deduplicate repeated response text. Never store raw vectors or model credentials.
    texts = {}
    records = []
    for key, pair in pairs.items():
        for side, member in zip("AB", pair, strict=True):
            rid = member["id"]
            for i, _ in enumerate(member["expected"]):
                rec = {"pair": key, "side": side, "turn": i + 1, "id": rid}
                for model in MODELS:
                    p = preds[model][rid][i]
                    msg = texts.setdefault(p["reply"], len(texts))
                    err, adv = errors[model][rid][i]
                    rec[model] = [
                        p["topic"],
                        p["mode"],
                        p["facts"],
                        msg,
                        err,
                        adv,
                        obligations[model][rid, i],
                    ]
                rec["retrieval"] = traces["VN61"][rid][i]
                records.append(
                    json.dumps(rec, ensure_ascii=False, separators=(",", ":"))
                )
    return {
        "results.json": json.dumps(result, indent=2, ensure_ascii=False) + "\n",
        "replies.json": json.dumps(list(texts), indent=2, ensure_ascii=False) + "\n",
        "replay.jsonl": "\n".join(records) + "\n",
    }


def run():
    SEAL["verify"]("freeze.json")
    SEAL["verify"]("data.lock.json")
    helper = V4["helpers"]()
    rows = load(HERE / "input.json")
    helper["E"]["validate_input"](rows)
    predictions, traces = {}, {}
    predictions["VN51"], traces["VN51"] = OLD["predict"](rows, "hybrid")
    predictions["VN51_reset"], _ = OLD["predict"](rows, "hybrid", reset=True)
    predictions["VN6"], traces["VN6"] = LAST["predict"](rows, "hybrid")
    predictions["VN6_reset"], _ = LAST["predict"](rows, "hybrid", reset=True)
    predictions["local"], traces["local"] = predict(rows, "hybrid", local=True)
    for name, strategy in ROUTES.items():
        predictions[name], traces[name] = predict(rows, strategy)
    predictions["VN61_reset"], _ = predict(rows, "hybrid", reset=True)
    SEAL["verify"]("freeze.json")
    SEAL["verify"]("data.lock.json")
    pairs, audit = SEAL["validate"](rows, load(HERE / "oracle.json"))
    return score(rows, pairs, audit, helper, predictions, traces)


def replay():
    text = load(HERE / "replies.json")
    data = {r["id"]: r["turns"] for r in load(HERE / "input.json")}
    gold = {r["id"]: r for r in load(HERE / "oracle.json")}
    fields = (
        "topic",
        "mode",
        "facts",
        "reply",
        "errors",
        "advice_errors",
        "obligation_errors",
    )
    for rec in map(json.loads, read(HERE / "replay.jsonl").splitlines()):
        rid = rec.pop("id")
        meta = gold[rid]
        i = rec["turn"] - 1
        check(meta["family"] == rec["pair"], "pair mismatch")
        rec.update(
            text=data[rid][i],
            kind=meta["kind"],
            style=meta["style"],
            gold=meta["expected"][i],
        )
        for model in MODELS:
            p = dict(zip(fields, rec[model], strict=True))
            p["reply"] = text[p["reply"]]
            rec[model] = p
        yield rec


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for name, content in run().items():
        if args.write:
            with (HERE / name).open("x", encoding="utf8", newline="\n") as stream:
                stream.write(content)
        check(read(HERE / name) == content, name + " drift")
    print("VN5.1, VN6, VN6.1 and six controls verified. HOLD.")
