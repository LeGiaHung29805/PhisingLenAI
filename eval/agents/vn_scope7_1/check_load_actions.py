"""Post-hoc action and evidence audit on the 12 extra load dialogs only."""

import argparse
import json
import runpy
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
L = runpy.run_path(str(HERE / "load_sessions.py"))
EVIDENCE = runpy.run_path(str(HERE / "evidence_coverage.py"))
M = EVIDENCE["M"]
check, load = M["check"], M["load"]
V4 = M["V4"]
actions = runpy.run_path(str(HERE.parent / "vn_scope3/actions.py"))["score"]
steps = runpy.run_path(str(HERE.parent / "vn_scope4/obligations.py"))["score"]
match = V4["helpers"]()["E"]["match"]
KB = load(V4["KB"] / "dialogue-kb.json")
TARGET = HERE / "load-actions.json"


def evaluate(cases, pred, bound):
    counts = defaultdict(Counter)
    failures = []
    for i, case in enumerate(cases, 1):
        group = case["topic"]
        valid = True
        for turn, (ref, out) in enumerate(
            zip(case["turns"], pred[str(i)], strict=True), 1
        ):
            gold = {"topic": group, "mode": ref["mode"], "facts": ref["facts"]}
            text_errors = match(gold, out, KB)
            advice = actions(gold, out)
            obligations = steps(gold, out["reply"])
            scoped = gold["mode"] in {"ANSWER", "RETRACT"}
            errors = {
                "errors": text_errors,
                "advice_errors": advice,
                "obligation_errors": obligations,
            }
            ok = not any(errors.values())
            if scoped:
                required = [bound[group, code][0] for code in gold["facts"]]
                levels = [
                    value
                    for code in gold["facts"]
                    for value in bound[group, code][1].values()
                ]
                check(bool(levels) and required, "empty action")
                check(
                    ok
                    == EVIDENCE["match"]({"out": {**out, **errors}}, "out", required),
                    "unbound wording",
                )
                kind = (
                    "gap"
                    if "GAP" in levels
                    else "context"
                    if "CONTEXT" in levels
                    else "direct_draft"
                )
            if not ok:
                valid = False
                failures.append(
                    {
                        "probe": i,
                        "turn": turn,
                        "topic": group,
                        "mode": out["mode"],
                        "facts": out["facts"],
                        "expected": gold["facts"],
                        "reply": out["reply"],
                        **errors,
                    }
                )
            for topic in (group, "ALL"):
                part = counts[topic]
                part["turns"] += 1
                part["passed"] += int(ok)
                part["critical"] += int(
                    "unsafe" in advice
                    or any(e.startswith("critical:") for e in obligations)
                )
                part["obligation_passed"] += int(
                    scoped and not advice and not obligations
                )
                if scoped:
                    part["required"] += 1
                    part["matched"] += int(ok)
                    if ok:
                        part[kind] += 1
                else:
                    part["fallback"] += 1
                    part["fallback_ok"] += int(ok)
        for topic in (group, "ALL"):
            counts[topic]["dialogs"] += 1
            counts[topic]["all_turns_ok"] += int(valid)
    for part in counts.values():
        check(
            part["matched"] == sum(part[k] for k in ("direct_draft", "context", "gap")),
            "bad evidence partition",
        )
    return {"totals": dict(counts), "mismatches": failures}


def run(raw=False):
    L["verify"](M)
    cases = load(L["PROBES"])["cases"]
    inputs = [
        {"id": str(i), "turns": [turn["text"] for turn in case["turns"]]}
        for i, case in enumerate(cases, 1)
    ]
    models = {
        "VN51": M["C"]["OLD"]["predict"](inputs, "hybrid")[0],
        "VN7": M["C"]["predict"](inputs, "hybrid")[0],
    }
    models["VN71"], traces = M["predict"](inputs, "hybrid")
    dialogs, reference, detail = L["corpus"]()
    record = load(HERE / "session-load.json")
    check(
        detail == record["probes"] and len(cases) == 12 and len(reference) == 492,
        "wrong load cohort",
    )
    for ix, row in enumerate(inputs):
        uid = row["id"]
        local = L["token"](list(zip(models["VN71"][uid], traces[uid], strict=True)))
        check(
            dialogs[480 + ix] == row["turns"] and local == reference[480 + ix],
            "mismatched load reference",
        )
    bound = EVIDENCE["bindings"](raw)
    result = {
        "scope": "AFTER_LOAD_UNIQUE_PROBES",
        "decision": "HOLD",
        "providers": 0,
        "publishable": 0,
        "human_eval": "NOT_RUN",
        "models": {
            label: evaluate(cases, pred, bound) for label, pred in models.items()
        },
    }
    L["verify"](M)
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--raw", action="store_true")
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    if args.write and not args.raw:
        cli.error("record only after local snapshot checks")
    report = run(args.raw)
    if args.write:
        with TARGET.open("x", encoding="utf8", newline="\n") as stream:
            stream.write(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    check(load(TARGET) == report, "changed probe results")
    for name, row in report["models"].items():
        print(name, row["totals"]["ALL"])
