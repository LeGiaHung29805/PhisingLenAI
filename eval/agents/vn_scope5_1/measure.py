"""Optional, post-hoc serial timings for frozen, local Agent.step calls only."""

import argparse
import hashlib
import json
import math
import runpy
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROUTES = ("rules", "sparse", "dense", "hybrid")


def digest(values):
    return hashlib.sha256(
        json.dumps(values, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def summarize(samples):
    if not samples or any(type(v) is not int or v < 0 for v in samples):
        raise ValueError("invalid durations")
    ordered = sorted(samples)
    return {
        "n": len(ordered),
        **{
            "p" + str(p) + "_us": round(
                ordered[math.ceil(len(ordered) * p / 100) - 1] / 1000, 2
            )
            for p in (50, 95, 99)
        },
    }


def no_io(event, args):
    if event == "open" or event.startswith(
        ("socket.", "subprocess.", "os.system", "ctypes.")
    ):
        raise RuntimeError("offline boundary: " + event)


def worker():
    start = time.perf_counter_ns()
    agent = runpy.run_path(str(HERE / "agent.py"))["Agent"]
    init_us = round((time.perf_counter_ns() - start) / 1000, 2)
    sys.addaudithook(no_io)
    dialogs = json.loads(sys.stdin.buffer.read())
    if not all(
        isinstance(d, list) and all(isinstance(t, str) for t in d) for d in dialogs
    ):
        raise ValueError("expected synthetic dialogues")
    timings = {k: [] for k in ROUTES}
    fingerprints = {}
    for iteration in range(5):
        order = ROUTES[iteration % 4 :] + ROUTES[: iteration % 4]
        for name in order:
            out = []
            ns = []
            for turns in dialogs:
                bot = agent(name)
                for text in turns:
                    begin = time.perf_counter_ns()
                    p = bot.step(text)
                    ns.append(time.perf_counter_ns() - begin)
                    out.append(p)
            key = digest(out)
            if fingerprints.setdefault(name, key) != key:
                raise ValueError("non-deterministic output")
            if iteration:
                timings[name].extend(ns)
    return {
        "setup_us": init_us,
        "control": fingerprints,
        "routes": {k: summarize(x) for k, x in timings.items()},
    }


def run():
    m = runpy.run_path(str(HERE / "compare.py"))
    verify = m["SEAL"]["verify"]
    verify("freeze.json")
    verify("data.lock.json")
    rows = m["load"](HERE / "input.json")
    dialogs = [d["turns"] for d in rows]
    start = datetime.now(UTC).replace(microsecond=0).isoformat()
    proc = subprocess.run(
        [
            sys.executable,
            "-I",
            "-S",
            "-X",
            "utf8",
            str(HERE / "measure.py"),
            "--worker",
        ],
        input=json.dumps(dialogs),
        capture_output=True,
        text=True,
        check=True,
        timeout=240,
    )
    measured = json.loads(proc.stdout)
    verify("freeze.json")
    verify("data.lock.json")
    fingerprints = measured.pop("control")
    # Re-execute the isolated evaluator for each strategy outside the timed region.
    for name in ROUTES:
        pred, _ = m["predict"](rows, name)
        outputs = [p for row in rows for p in pred[row["id"]]]
        m["check"](digest(outputs) == fingerprints[name], "benchmark drift: " + name)
        m["check"](len(outputs) * 4 == measured["routes"][name]["n"], "turn count")
    verify("freeze.json")
    verify("data.lock.json")
    return {
        "utc": start,
        "python": sys.version.split()[0],
        "platform": sys.platform,
        "scope": "serial_local_Agent.step_only",
        "warmup": 1,
        "repeats": 4,
        "turns": sum(map(len, dialogs)),
        "matched_isolated_output": True,
        **measured,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    result = worker() if args.worker else run()
    if args.write:
        with (HERE / "latency.json").open("x", encoding="utf8", newline="\n") as stream:
            stream.write(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))
