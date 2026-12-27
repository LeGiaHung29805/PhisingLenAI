"""Use the already-opened VN4 and VN5 inputs for development. Never a new score."""

import argparse
import json
import runpy
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
V5 = HERE.parent / "vn_scope5"
M = runpy.run_path(str(V5 / "compare.py"))
V4 = M["V4"]
load = M["load"]


def known(agent, path, *, inspect=False, strategy="hybrid"):
    pairs = defaultdict(list)
    for row in load(path / "oracle.json"):
        pairs[row["family"]].append(row)
    data = {r["id"]: r["turns"] for r in load(path / "input.json")}
    kb = load(V4["KB"] / "dialogue-kb.json")
    action = runpy.run_path(str(V4["BASE"] / "actions.py"))["score"]
    Index = runpy.run_path(str(V4["BASE"] / "rag.py"))["Index"]
    output = {}
    why = Counter()
    traces = {}
    for rid, turns in data.items():
        session = agent(strategy)
        output[rid] = []
        traces[rid] = []
        for t in turns:
            output[rid].append(session.step(t))
            why[session.reason] += 1
            traces[rid].append(session.reason)
    metrics, hits, errors, _ = V4["legacy"]["evaluate"](
        pairs, output, V4["helpers"]()["E"], kb, action, Index(fixture=True), Index()
    )
    V4["extended"](pairs, output, metrics, hits, errors)
    focus = V4["priority"]
    baseline = load(path / "results.json")
    older = "VN5" if path == V5 else "VN4"
    ref = [json.loads(s) for s in M["read"](path / "replay.jsonl").splitlines()]
    tables = defaultdict(list)
    for r in ref:
        tables[r["pair"], r["side"]].append(r[older])
    gold = [(key, ab) for key in pairs for ab in "AB"]
    invalid = []
    gains = []
    losses = []
    new_errors = []
    repairs = []
    for key in pairs:
        old = all(not tables[key, s][-1]["errors"] for s in "AB")
        if hits[key] and not old:
            gains.append(key)
        if not hits[key] and old:
            losses.append(key)
    assert sum(hits.values()) == baseline["metrics"][older]["both_final"][0] + len(
        gains
    ) - len(losses)
    for key, ab in gold:
        row = pairs[key][int(ab == "B")]
        rid = row["id"]
        for j, t in enumerate(data[rid]):
            g = row["expected"][j]
            p = output[rid][j]
            was = tables[key, ab][j]
            err = errors[rid][j][0]
            ref_id = f"{key}{ab}.{j + 1}"
            if bool(err) != bool(was["errors"]):
                (new_errors if err else repairs).append(ref_id)
            if err:
                invalid.append(
                    {
                        "id": ref_id,
                        "topic": row["group"],
                        "first": j == 0,
                        "final": j == len(data[rid]) - 1,
                        "text": t,
                        "gold": g["facts"] or g["mode"],
                        "predicted": p["facts"] or p["mode"],
                        "reason": traces[rid][j],
                        "new": not bool(was["errors"]),
                        "focus": row["group"] in focus,
                        "false": bool(g["mode"] in ("OTHER", "CLARIFY") and p["facts"]),
                    }
                )
    if inspect:
        report = HERE.parents[2] / "artifacts/runs" / f"vn51-dev-{older}.json"
        report.parent.mkdir(exist_ok=True, parents=True)
        report.write_text(
            json.dumps(invalid, ensure_ascii=False, indent=1), encoding="utf8"
        )
    return {
        "development_only": True,
        "data": older,
        "metrics": metrics,
        "gained": gains,
        "lost": losses,
        "new_turn_errors": new_errors,
        "fixed_turns": len(repairs),
        "reasons": dict(sorted(why.items())),
    }


def run(inspect=False, paths=None, strategy="hybrid"):
    M["SEAL"]["verify"]("freeze.json")
    M["SEAL"]["verify"]("data.lock.json")
    V4["verify"]("freeze.json")
    V4["verify"]("data.lock.json")
    agent = runpy.run_path(str(HERE / "agent.py"))["Agent"]
    return [
        known(agent, p, inspect=inspect, strategy=strategy)
        for p in (paths or (V5, V5.parent / "vn_scope4"))
    ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--inspect", action="store_true")
    parser.add_argument("--vn5", action="store_true")
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--verify", action="store_true")
    opts = parser.parse_args()
    result = run(opts.inspect, [V5] if opts.vn5 else None)
    for row in result:
        print(
            row["data"],
            {
                k: row["metrics"][k][0]
                for k in (
                    "both_final",
                    "priority_pair",
                    "joint_action",
                    "false_attribution",
                    "priority_false",
                    "turn",
                    "stale_final",
                )
            },
            "new_errors",
            len(row["new_turn_errors"]),
            "lost",
            len(row["lost"]),
        )
    if opts.write:
        assert len(result) == 2
        (HERE / "development.json").write_text(
            json.dumps(result, indent=2) + "\n", encoding="utf8", newline="\n"
        )
    if opts.verify:
        M["check"](result == load(HERE / "development.json"), "known data drift")
