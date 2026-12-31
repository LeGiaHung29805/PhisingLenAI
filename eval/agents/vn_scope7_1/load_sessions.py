"""Evaluate serial steps in interleaved offline sessions, with no model service.

The parent alone has access to the reference outputs. Each worker receives only
text, opaque ordering and an owner range. Never write transcripts to timing logs.
"""

import argparse
import hashlib
import itertools
import json
import math
import os
import runpy
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROBE_PIN = "519f179224f98252a2e63a5df99274fd0dcef236cffa5d1c51c0fb1980d2e889"
SIZES = (100, 1000, 10000, 100000)
WINDOW = 16
WAVE = 5000
PRIORITY = getattr(subprocess, "IDLE_PRIORITY_CLASS", 0)
TARGET = HERE / "session-load.json"
PROBES = HERE / "load-probes.vi.json"


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def token(record):
    return hashlib.sha256(
        json.dumps(record, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def assignment(owner, multi):
    # First two positions in a pair: same opening with opposite corrections.
    primary = (137 * owner + 33) % 480
    return (primary ^ 1, 480 + owner % 12) if multi else (primary,)


def child():
    start = time.perf_counter_ns()
    agent = runpy.run_path(str(HERE / "agent.py"))
    boot = time.perf_counter_ns() - start
    sys.addaudithook(agent["M"]["boundary"])
    data = json.loads(sys.stdin.buffer.read())
    dialogs = data["dialogs"]
    check(
        len(dialogs) == 492 and all(isinstance(t, str) for row in dialogs for t in row),
        "text only",
    )
    timings = {"first": Counter(), "later": Counter()}
    counts = Counter()
    lo, hi = data["lo"], data["hi"]
    multi = data["two"]
    for base in range(lo, hi, WINDOW):
        sessions = {}
        for owner in range(base, min(base + WINDOW, hi)):
            for seq, idx in enumerate(assignment(owner, multi)):
                sessions[owner, seq] = agent["Agent"]("hybrid"), idx, []
        lines = timings["first" if base == lo else "later"]
        for turn in range(6):
            for bot, idx, rows in sessions.values():
                if turn >= len(dialogs[idx]):
                    continue
                text = dialogs[idx][turn]
                tick = time.perf_counter_ns()
                reply = bot.step(text)
                elapsed = time.perf_counter_ns() - tick
                lines[(elapsed + 500) // 1000] += 1
                rows.append((reply, bot.trace))
        for _, idx, rows in sessions.values():
            check(len(rows) == len(dialogs[idx]), "incomplete conversation")
            counts[idx, token(rows)] += 1
    return {
        "boot_us": round(boot / 1000),
        "hist": timings,
        "counts": [[i, hits, value] for (i, hits), value in sorted(counts.items())],
    }


def launch(payload):
    # Low priority on Windows. Do not pass provider credentials or a database DSN.
    env = {
        k: v
        for k, v in os.environ.items()
        if k.upper()
        in {
            "PATH",
            "SYSTEMROOT",
            "TEMP",
            "TMP",
            "USERPROFILE",
            "HOME",
            "LOCALAPPDATA",
            "APPDATA",
            "WINDIR",
            "COMSPEC",
        }
    }
    proc = subprocess.run(
        [
            sys.executable,
            "-I",
            "-S",
            "-X",
            "utf8",
            str(HERE / "load_sessions.py"),
            "--child",
        ],
        env=env,
        creationflags=PRIORITY,
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        check=False,
        timeout=7200,
    )
    check(proc.returncode == 0, "load worker failed: " + proc.stderr[-700:])
    return json.loads(proc.stdout)


def verify(m):
    for name in ("freeze.json", "data.lock.json"):
        m["SEAL"]["verify"](name)
    check(
        hashlib.sha256(m["read"](PROBES).encode()).hexdigest() == PROBE_PIN,
        "load probe drift",
    )


def corpus():
    m = runpy.run_path(str(HERE / "compare.py"))
    verify(m)
    dialogs = []
    expected = []
    for row in m["replay"]():
        if row["turn"] == 1:
            dialogs.append([])
            expected.append([])
        dialogs[-1].append(row["text"])
        expected[-1].append(
            (
                {k: row["VN71"][k] for k in ("topic", "mode", "facts", "reply")},
                row["retrieval"],
            )
        )
    check(len(expected) == 480 and sum(map(len, expected)) == 2310, "invalid source")
    check(
        all(
            l[:-2] == r[:-2] and l[-1] == r[-1] and l[-2] != r[-2]
            for l, r in zip(dialogs[::2], dialogs[1::2], strict=True)
        ),
        "paired input required",
    )
    probes = m["load"](PROBES)["cases"]
    extra = [
        {"id": str(i), "turns": [x["text"] for x in entry["turns"]]}
        for i, entry in enumerate(probes)
    ]
    fold = m["SEAL"]["fold"]
    old = {
        fold(t)
        for label in ("4", "5", "5_1", "6", "6_1", "7", "7_1")
        for d in m["load"](HERE.parent / ("vn_scope" + label) / "input.json")
        for t in d["turns"]
    }
    seen = {fold(t) for d in extra for t in d["turns"]}
    check(len(seen) == 48 and not old.intersection(seen), "probe overlap")
    predictions, traces = m["predict"](extra, "hybrid")
    detail = []
    for i, (probe, record) in enumerate(zip(probes, extra, strict=True)):
        answers = predictions[str(i)]
        dialogs.append(record["turns"])
        expected.append(list(zip(answers, traces[str(i)], strict=True)))
        misses = []
        for j, (out, truth) in enumerate(zip(answers, probe["turns"], strict=True), 1):
            if (
                out["topic"] != probe["topic"]
                or out["mode"] != truth["mode"]
                or sorted(out["facts"]) != sorted(truth["facts"])
            ):
                misses.append(
                    {
                        "turn": j,
                        "topic": out["topic"],
                        "mode": out["mode"],
                        "facts": out["facts"],
                    }
                )
        detail.append({"probe": i + 1, "topic": probe["topic"], "misses": misses})
    verify(m)
    return dialogs, list(map(token, expected)), detail


def quantiles(values):
    n = sum(values.values())
    result = {"n": n}
    for p in (50, 95, 99):
        count = 0
        for duration, freq in sorted(values.items()):
            count += freq
            if count >= math.ceil(n * p / 100):
                result["p" + str(p) + "_ms"] = duration / 1000
                break
    return result


def wave(start, end, multi, workers, dialogs, ref):
    intervals = [start + (end - start) * i // workers for i in range(workers + 1)]
    payloads = [
        {"lo": lo, "hi": hi, "dialogs": dialogs, "two": multi}
        for lo, hi in itertools.pairwise(intervals)
    ]
    tick = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        reports = list(pool.map(launch, payloads))
    elapsed = time.perf_counter() - tick
    hist = {"first": Counter(), "later": Counter()}
    actual = Counter()
    changed = Counter()
    for out in reports:
        for idx, digest, count in out["counts"]:
            actual[idx] += count
            if ref[idx] != digest:
                changed[idx] += count
        for stage, series in out["hist"].items():
            hist[stage].update({int(us): n for us, n in series.items()})
    scheduled = Counter(
        i for owner in range(start, end) for i in assignment(owner, multi)
    )
    check(actual == scheduled, "lost or duplicated sessions")
    check(
        sum(len(dialogs[idx]) * n for idx, n in scheduled.items())
        == sum(sum(c.values()) for c in hist.values()),
        "missing timings",
    )
    return {
        "seconds": round(elapsed, 3),
        "changed": dict(changed),
        "boot_us": [x["boot_us"] for x in reports],
        "hist": hist,
    }


def combine(waves, n, multi):
    hist = {"first": Counter(), "later": Counter()}
    changed = Counter()
    inits = []
    for part in waves:
        for name, series in part["hist"].items():
            hist[name].update({int(us): c for us, c in series.items()})
        changed.update(part["changed"])
        inits.extend(part["boot_us"])
    total = hist["first"] + hist["later"]
    seconds = round(sum(w["seconds"] for w in waves), 3)
    check(seconds > 0 and len(inits) > 0, "empty run")
    return {
        "owners": n,
        "sessions": n * (1 + int(multi)),
        "additional_probe_sessions": n if multi else 0,
        "turns": sum(total.values()),
        "changed_dialogues": sum(changed.values()),
        "changed_indices": dict(changed),
        "step": quantiles(total),
        "first_window": quantiles(hist["first"]),
        "subsequent": quantiles(hist["later"]),
        "worker_boot": quantiles(Counter(inits)),
        "waves": len(waves),
        "elapsed_s": seconds,
        "turns_per_second_including_setup": round(sum(total.values()) / seconds, 2),
    }


def signature(dialogs, ref, workers):
    return token(
        [
            dialogs,
            ref,
            workers,
            sys.version,
            sys.platform,
            Path(__file__).read_text(encoding="utf8"),
        ]
    )


def run(directory, workers, sizes):
    dialogs, ref, detail = corpus()
    digest = signature(dialogs, ref, workers)
    directory.mkdir(parents=True, exist_ok=True)
    summary = {
        "scope": "OFFLINE_INTERLEAVED_AGENT_ONLY",
        "probes": detail,
        "workers": workers,
        "window_per_worker": WINDOW,
        "wave_owners": WAVE,
        "run_signature": digest,
        "python": sys.version.split()[0],
        "platform": sys.platform,
        "rounds": [],
    }
    for n in sizes:
        for multi in (False, True):
            pieces = []
            for start in range(0, n, WAVE):
                edge = min(start + WAVE, n)
                key = f"{n}-{int(multi) + 1}-{start}-{edge}"
                path = directory / (key + ".json")
                if not path.exists():
                    stamp = datetime.now(UTC).isoformat()
                    result = wave(start, edge, multi, workers, dialogs, ref)
                    record = {
                        "key": key,
                        "started": stamp,
                        "signature": digest,
                        "result": result,
                    }
                    record["check"] = token(json.loads(json.dumps(record)))
                    with path.open("x", encoding="utf8", newline="\n") as stream:
                        stream.write(json.dumps(record, separators=(",", ":")) + "\n")
                record = json.loads(path.read_text(encoding="utf8"))
                expected = record.pop("check")
                check(
                    record["signature"] == digest
                    and record["key"] == key
                    and token(record) == expected,
                    "wrong load checkpoint",
                )
                pieces.append(record["result"])
                print(
                    key,
                    "seconds",
                    pieces[-1]["seconds"],
                    "deviations",
                    sum(pieces[-1]["changed"].values()),
                    flush=True,
                )
            combined = combine(pieces, n, multi)
            summary["rounds"].append(combined)
            check(
                not combined["changed_dialogues"],
                "outputs changed from single-session predictions",
            )
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--child", action="store_true")
    parser.add_argument("--directory", type=Path)
    parser.add_argument("--workers", type=int, choices=range(1, 5), default=3)
    parser.add_argument("--small", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.child:
        print(json.dumps(child(), separators=(",", ":")))
    elif not args.directory or args.small and args.write:
        parser.error("specify a local checkpoint directory, publish full runs only")
    else:
        report = run(args.directory, args.workers, SIZES[:1] if args.small else SIZES)
        if args.write:
            with TARGET.open("x", encoding="utf8", newline="\n") as f:
                f.write(json.dumps(report, indent=2) + "\n")
        if args.write:
            check(
                report == json.loads(TARGET.read_text(encoding="utf8")),
                "load report mismatch",
            )
        print(
            "verified",
            sum(x["sessions"] for x in report["rounds"]),
            "sessions",
            sum(x["turns"] for x in report["rounds"]),
            "turns",
        )
