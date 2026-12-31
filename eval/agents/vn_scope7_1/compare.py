"""Compare two fixed baselines and a candidate on the same focused edit challenge."""

import argparse
import json
import runpy
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
C = runpy.run_path(str(HERE.parent / "vn_scope7/compare.py"))
SEAL = runpy.run_path(str(HERE / "seal.py"))
M, V4, V5 = C["M"], C["V4"], C["V5"]
load, read, check = (C[k] for k in ("load", "read", "check"))
MODELS = ("VN51", "VN7", "VN71")
TOPICS = C["TOPICS"]


def predict(rows, strategy, reset=False):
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


def both_edits(pair, errors, obligations):
    for member in pair:
        rid = member["id"]
        for i in (-2, -1):
            context, action = errors[rid][i]
            if context or action or obligations[rid, len(errors[rid]) + i]:
                return False
    return True


def score(pairs, audit, helper, preds, traces):
    result = {
        "decision": "HOLD",
        "overlap": audit,
        "primary": "both_interventions_and_recaps",
        "metrics": {},
        "revisions": {},
        "retrieval": {},
        "paired": {},
        "paired_final": {},
        "ablation": {},
    }
    hits, strict, errors, obligations = {}, {}, {}, {}
    for name, items in preds.items():
        metric, hits[name], errors[name], _, obligations[name] = C["score_one"](
            pairs, items, helper
        )
        result["metrics"][name] = metric
        edits = C["revision_scores"](pairs, items, errors[name], obligations[name])
        result["revisions"][name] = edits
        strict[name] = {
            k: both_edits(two, errors[name], obligations[name])
            for k, two in pairs.items()
        }
        check(
            edits["all/both_branches"] == [sum(strict[name].values()), len(pairs)],
            "primary metric mismatch",
        )
        if name in traces:
            result["retrieval"][name] = {
                key: M["retrieval"](pairs, traces[name], field)
                for key, field in (("top", "top"), ("grounded", "grounded"))
            }
    for base in MODELS[:-1]:
        result["paired"][base] = C["delta"](pairs, strict[base], strict["VN71"])
        result["paired_final"][base] = C["delta"](pairs, hits[base], hits["VN71"])
    for base in ("rules", "bm25", "gemini", "reset"):
        result["ablation"][base] = {
            "changed_turns": sum(
                a != b
                for rid in preds[base]
                for a, b in zip(preds[base][rid], preds["VN71"][rid], strict=True)
            ),
            "changed_top": sum(
                a["top"] != b["top"]
                for rid in traces[base]
                for a, b in zip(traces[base][rid], traces["VN71"][rid], strict=True)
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
                rec["retrieval"] = traces["VN71"][rid][i]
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
    rows = load(HERE / "input.json")
    helper = V4["helpers"]()
    helper["E"]["validate_input"](rows)
    preds, traces = {}, {}
    preds["VN51"], traces["VN51"] = C["OLD"]["predict"](rows, "hybrid")
    preds["VN7"], traces["VN7"] = C["predict"](rows, "hybrid")
    for name, route in (
        ("VN71", "hybrid"),
        ("rules", "rules"),
        ("bm25", "sparse"),
        ("gemini", "dense"),
        ("reset", "hybrid"),
    ):
        preds[name], traces[name] = predict(rows, route, reset=name == "reset")
    SEAL["verify"]("freeze.json")
    SEAL["verify"]("data.lock.json")
    pairs, report = SEAL["audit"](rows, load(HERE / "oracle.json"))
    return score(pairs, report, helper, preds, traces)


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
    print("VN5.1, VN7, VN7.1 and four controls verified. HOLD.")
