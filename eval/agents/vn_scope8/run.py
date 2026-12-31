"""Predict without importing labels or metrics. A live request is opt-in and journaled before send."""

import argparse
import json
import os
import runpy
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from getpass import getpass
from hashlib import sha256
from pathlib import Path
from time import perf_counter, sleep

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]
SRC = ROOT / "src/phisinglenai/agents/vn_scope8"
REF = "23dcd5a71ec0c7dac19531d7ca630dfa03164b1b"
sys.path.insert(0, str(ROOT / "src"))
from phisinglenai.agents.vn_scope8 import Agent, ReviewIndex, gemini


def canonical(item):
    return json.dumps(item, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(data):
    return sha256(data.encode()).hexdigest()


def read(name):
    return json.loads((BASE / name).read_text(encoding="utf8"))


def save(name, obj):
    (BASE / name).write_text(canonical(obj) + "\n", encoding="utf8", newline="\n")


def files(data):
    paths = [
        BASE / x
        for x in (
            ["input.json", "labels.json", "author.py", "situations.vi", "overlap.json"]
            if data
            else ["run.py", "protocol.md", "score.py", "rubric.py", "verify.py"]
        )
    ]
    if not data:
        paths += sorted(p for p in SRC.iterdir() if p.suffix in (".py", ".json"))
    return {p.relative_to(ROOT).as_posix(): digest(p.read_text(encoding="utf8")) for p in paths}


def check_lock():
    for name, kind in [("freeze.json", False), ("data.lock.json", True)]:
        if files(kind) != read(name):
            raise RuntimeError("frozen files changed")


def fingerprint(q):
    return digest(canonical(gemini.payload(q)))


def version71(folder):
    def git(*args):
        return subprocess.check_output(["git", "-C", folder, *args], text=True).strip()

    if git("rev-parse", "HEAD") != REF or git("status", "--porcelain", "--untracked-files=no"):
        raise RuntimeError("expected clean VN71 checkout")
    return runpy.run_path(str(folder / "eval/agents/vn_scope7_1/agent.py"))["Agent"]


def predict(turns, idx, *, selective=False, ref=None, resolve=None):
    agent = ref("sparse") if ref else Agent(idx, enabled=selective, consent=selective, synthetic=True)
    outputs = []
    ops = []
    start = perf_counter()
    for j, turn in enumerate(turns):
        if ref:
            answer = agent.step(turn)
        else:
            ops.append(agent.ingest(turn))
        # One evaluation request after the user intervention and one at the recap.
        if j >= len(turns) - 2:
            if not ref:
                answer = agent.respond(resolve)
            outputs.append(answer)
    return dict(outputs=outputs, ops=ops, ms=round((perf_counter() - start) * 1000, 3))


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
    save(name, dict(turns=items, replies=table))


def plan(rows, idx, ref):
    old = {}
    local = {}
    needed = {}
    for row in rows:
        uid, turns = row["id"], row["turns"]
        old[uid] = predict(turns, idx, ref=ref)
        local[uid] = predict(turns, idx)

        def eligible(q):
            if uid in needed:
                raise ValueError("second call")
            needed[uid] = fingerprint(q)

        predict(turns, idx, selective=True, resolve=eligible)
    pack("vn71.json", old)
    pack("local.json", local)
    save("route.json", needed)
    print("Eligible", len(needed), "of", len(rows))


def journal():
    path = BASE / "calls.jsonl"
    rows = (
        [json.loads(row) for row in path.read_text(encoding="utf8").splitlines()]
        if path.exists()
        else []
    )
    attempts = {}
    for row in rows:
        uid = row["id"]
        previous = attempts.get(uid)
        if previous is None and row["status"] == "RESERVED":
            attempts[uid] = row
        elif (
            previous
            and previous["status"] == "RESERVED"
            and previous["hash"] == row["hash"]
            and row["status"] != "RESERVED"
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

        def gather(q):
            if fingerprint(q) != plan.get(uid):
                raise ValueError("query changed")
            if uid not in existing:
                todo.append((uid, q))

        predict(row["turns"], idx, selective=True, resolve=gather)
    if len(todo) + len(existing) != len(plan) or len(set(x[0] for x in todo)) != len(todo):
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


def replay(rows, idx):
    schedule = read("route.json")
    attempts = journal()
    if set(attempts) != set(schedule):
        raise RuntimeError("unfinished run")
    results = {}
    seen = set()
    for row in rows:
        uid = row["id"]

        def resolve(q):
            entry = attempts[uid]
            if uid in seen or fingerprint(q) != entry["hash"] or entry["hash"] != schedule[uid]:
                raise ValueError("unsafe replay")
            seen.add(uid)
            if entry["status"] == "OK":
                if entry.get("version") != gemini.MODEL:
                    raise ValueError("model drift")
                return {int(k): (None if c == "UNKNOWN" else c) for k, c in entry["result"].items()}

        results[uid] = predict(row["turns"], idx, selective=True, resolve=resolve)
        # Wall time estimate based on measured HTTP, not a live serving latency.
        results[uid]["ms"] += attempts.get(uid, {}).get("ms", 0)
    if seen != set(schedule):
        raise ValueError("route drift")
    pack("selective.json", results)
    print("Replayed", len(seen))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["plan", "live", "replay"])
    parser.add_argument("--ref", required=True, type=Path)
    args = parser.parse_args()
    check_lock()
    rows = read("input.json")
    if (
        len(rows) != 480
        or len({row["id"] for row in rows}) != 480
        or any(set(row) != {"id", "turns"} for row in rows)
    ):
        raise RuntimeError("input drift")
    idx = ReviewIndex(args.ref / "data/raw/agent-vn/vn5-sources")
    if args.mode == "plan":
        plan(rows, idx, version71(args.ref))
    elif args.mode == "live":
        live(rows, idx)
    else:
        replay(rows, idx)
