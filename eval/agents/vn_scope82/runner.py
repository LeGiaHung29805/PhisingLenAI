"""Only synthetic histories. Blind routing and one-shot calls with hash-bound receipts."""

import argparse
import json
import os
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from getpass import getpass
from pathlib import Path
from time import perf_counter, sleep

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]
PREVIOUS = BASE.parent / "vn_scope8"
SRC = ROOT / "src/phisinglenai/agents"
sys.path[:0] = [str(ROOT / "src"), str(PREVIOUS)]
from run import canonical, digest, fingerprint

from phisinglenai.agents.revision_scope import ScopedProposal as LocalRevisionAgent
from phisinglenai.agents.vn_scope8 import gemini
from phisinglenai.agents.vn_scope81.evidence import Index
from phisinglenai.agents.vn_scope82 import Agent


def index(ref):
    return Index(ref / "data/raw/agent-vn/vn5-sources", ROOT / "data/raw/agent-vn/vn81-sources")


def manifest(stage):
    if stage == "edition":
        paths = [
            BASE / p
            for p in (
                "protocol.md",
                "runner.py",
                "measure.py",
                "regression.py",
                "oracle.json",
                "check.py",
            )
        ]
        paths += [PREVIOUS / p for p in ("rubric.py", "run.py", "score.py", "verify.py")]
        paths += [
            SRC / "context_revision.py",
            SRC / "revision_scope.py",
            ROOT / "tests/unit/test_vn_scope82.py",
        ]
        for directory in (SRC / "vn_scope8", SRC / "vn_scope81", SRC / "vn_scope82"):
            paths.extend(p for p in directory.iterdir() if p.suffix in (".py", ".json"))
    elif stage == "data":
        paths = [
            BASE / p for p in ("author.py", "input.json", "labels.json", "situations.vi", "overlap.json")
        ]
    elif stage == "schedule":
        paths = [BASE / p for p in ("local.json", "prior.json", "route.json")]
    else:
        raise ValueError(stage)
    return {p.relative_to(ROOT).as_posix(): digest(p.read_text(encoding="utf8")) for p in sorted(paths)}


def check_lock(planned=False):
    for stage in ("edition", "data", "schedule") if planned else ("edition", "data"):
        if manifest(stage) != read(stage + ".lock.json"):
            raise RuntimeError("modified " + stage)


def read(name):
    return json.loads((BASE / name).read_text(encoding="utf8"))


def save(name, obj):
    (BASE / name).write_text(canonical(obj) + "\n", encoding="utf8", newline="\n")


def predict(turns, idx, *, selective=False, prior=False, resolve=None):
    agent = (
        LocalRevisionAgent(idx)
        if prior
        else Agent(idx, enabled=selective, consent=selective, synthetic=True)
    )
    start = perf_counter()
    outputs = []
    ops = []
    for pos, text in enumerate(turns):
        ops.append(agent.ingest(text))
        if pos >= len(turns) - 2:
            outputs.append(agent.respond(resolve))
    return {
        "outputs": outputs,
        "ops": ops,
        "reasons": getattr(agent, "reasons", []),
        "ms": round((perf_counter() - start) * 1000, 3),
    }


def pack(name, items):
    # Intern repeated full outputs. The grader checks the IDs again.
    table = {}
    for sample in items.values():
        refs = []
        for reply in sample["outputs"]:
            key = digest(canonical(reply))
            table[key] = reply
            refs.append(key)
        sample["outputs"] = refs
    save(name, {"turns": items, "replies": table})


def plan(rows, idx):
    if any((BASE / f).exists() for f in ("schedule.lock.json", "calls.jsonl", "route.json")):
        raise ValueError("do not rerun an existing trial")
    local = {}
    prior = {}
    needed = {}
    for row in rows:
        uid = row["id"]
        prior[uid] = predict(row["turns"], idx, prior=True)
        local[uid] = predict(row["turns"], idx)
        capture = []
        test = predict(row["turns"], idx, selective=True, resolve=capture.append)
        if len(capture) > 1 or len(capture) != test["outputs"][-1]["calls"]:
            raise ValueError("budget")
        if capture:
            needed[uid] = fingerprint(capture[0])
    pack("prior.json", prior)
    pack("local.json", local)
    save("route.json", needed)
    save("schedule.lock.json", manifest("schedule"))
    print("Eligible", len(needed), "of", len(rows))


def journal():
    path = BASE / "calls.jsonl"
    rows = (
        [json.loads(row) for row in path.read_text(encoding="utf8").splitlines()] if path.exists() else []
    )
    attempts = {}
    for row in rows:
        uid = row["id"]
        previous = attempts.get(uid)
        if (
            previous is None
            and row["status"] == "RESERVED"
            or (
                previous
                and previous["status"] == "RESERVED"
                and previous["hash"] == row["hash"]
                and row["status"] != "RESERVED"
            )
        ):
            attempts[uid] = row
        else:
            raise ValueError("duplicate or unreserved request")
    return attempts


def live(rows, idx):
    if not sys.stdin.isatty():
        raise RuntimeError("terminal required")
    plan = read("route.json")
    existing = journal()
    if not set(existing) <= set(plan):
        raise RuntimeError("unexpected prior ID")
    todo = []
    for row in rows:
        uid = row["id"]

        def gather(q, uid=uid):
            if fingerprint(q) != plan.get(uid):
                raise ValueError("query changed")
            if uid not in existing:
                todo.append((uid, q))

        predict(row["turns"], idx, selective=True, resolve=gather)
    if len(todo) + len(existing) != len(plan) or len({x[0] for x in todo}) != len(todo):
        raise ValueError("routing drift")
    if not todo:
        print("No pending requests")
        return
    secret = getpass("Gemini key (hidden): ").strip()
    if not secret:
        raise RuntimeError("missing key")

    def invoke(uid, q):
        rec = {"id": uid, "hash": plan[uid]}
        gemini.request(q, secret, rec)
        return rec

    def append(f, row):
        f.write(canonical(row) + "\n")
        f.flush()
        os.fsync(f.fileno())

    counts = Counter()
    with (
        (BASE / "calls.jsonl").open("a", encoding="utf8", newline="\n") as log,
        ThreadPoolExecutor(3) as pool,
    ):
        for start in range(0, len(todo), 3):
            jobs = []
            for uid, q in todo[start : start + 3]:
                append(log, {"id": uid, "hash": plan[uid], "status": "RESERVED"})
                jobs.append(pool.submit(invoke, uid, q))
                sleep(0.45)
            for job in jobs:
                record = job.result()
                append(log, record)
                counts[record["status"]] += 1
            print("Finished", sum(counts.values()), "of", len(todo), dict(counts), flush=True)
            if any(
                k in counts for k in ("MODEL_MISMATCH", "HTTP_400", "HTTP_401", "HTTP_403", "HTTP_429")
            ):
                return


def simulate(row, idx, route, events):
    uid = row["id"]
    queries = []

    def resolve(query):
        queries.append(query)
        event = events[uid]
        if event["status"] == "OK":
            return {int(i): None if value == "UNKNOWN" else value for i, value in event["result"].items()}
        return None

    observed = predict(row["turns"], idx, selective=True, resolve=resolve)
    calls = tuple(x["calls"] for x in observed["outputs"])
    if uid in route:
        event = events[uid]
        if len(queries) != 1 or fingerprint(queries[0]) != route[uid] or event["hash"] != route[uid]:
            raise ValueError("invalid query")
        if event["status"] == "OK" and event["version"] != gemini.MODEL:
            raise ValueError("model drift")
        if calls not in ((0, 1), (1, 1)) or not event.get("sent"):
            raise ValueError("budget or incomplete receipt")
        observed["ms"] += event["ms"]
    elif queries or calls != (0, 0):
        raise ValueError("ungated call")
    return observed


def replay(rows, idx):
    events = journal()
    plan = read("route.json")
    if set(events) != set(plan):
        raise ValueError("incomplete")
    if (BASE / "selective.json").exists():
        raise ValueError("replay already sealed")
    pack("selective.json", {row["id"]: simulate(row, idx, plan, events) for row in rows})
    print("Replayed", len(events))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["plan", "live", "replay"])
    parser.add_argument("--ref", required=True, type=Path)
    args = parser.parse_args()
    check_lock(args.mode != "plan")
    inputs = read("input.json")
    if (
        len(inputs) != 480
        or len({r["id"] for r in inputs}) != 480
        or any(set(r) != {"id", "turns"} for r in inputs)
    ):
        raise ValueError("invalid input")
    {"plan": plan, "live": live, "replay": replay}[args.mode](inputs, index(args.ref))
