"""Derive V1 release evidence using the normal gate and separate fault drills."""

import argparse
import json
from pathlib import Path

import stack
from job_proof import require, summarize
from latency_summary import stage_samples


def read(folder, key):
    return json.loads((folder / (key + ".json")).read_bytes())


def drill(folder, version, digest, good):
    meta = read(folder, "build")
    require(meta["db"] == version and meta["build"] == digest)
    log = (folder / "test.log").read_text(encoding="utf8")
    expected = [["request_received", "access_checked", "request_finished"]]
    if good:
        require(read(folder, "suite") == {"stage": "restart", "passed": True})
        require("3 passed" in log)
        require(
            read(folder, "lease")
            == {"refused_overflow": True, "delivered": 1, "duplicates": 0}
        )
        require(read(folder, "crash") == read(folder, "outage") == expected)
        require(read(folder, "crash-pending") == [0, 0, 0])
        require(read(folder, "outage-pending") == [3, 0, 0])
    else:
        require("2 failed" in log and not (folder / "suite.json").exists())
        require(
            read(folder, "crash") == [["request_received"]]
            and read(folder, "outage") == []
        )
    result = {k: read(folder, k) for k in ("crash", "outage")}
    if good:
        result.update(
            {k: read(folder, k) for k in ("crash-pending", "outage-pending", "lease")}
        )
    return result


def diagnostics(folder, digest, edge):
    meta = read(folder, "build")
    require(meta["build"] == digest and meta["edge"] == edge and meta["db"] == "pg18")
    require(read(folder, "suite") == {"stage": "steady", "passed": True})
    data = read(folder, "steady")
    waits = read(folder, "admission")
    require([r["users"] for r in data] == [10, 20, 30])
    for r, wait in zip(data, waits, strict=True):
        require(r["n"] == r["users"] * 20 == wait["n"] == r["trace"]["complete"])
        require(r["admission_probe"] and r["transport"] == "HTTPS edge")
        require(r["users"] == wait["users"] and (r["workers"], r["pool"]) == (6, 8))
        require(r["correct"] == r["n"] == r["paired_ingress"] == r["terminal"])
        require(r["fsync"] == r["synchronous_commit"] == "on")
    return {"build": digest, "timings": waits, "runs": data}


def distinct_runs(folders, snapshots):
    # Reject a second path or a copy of the same input passed as another run.
    for paths in ([f / "steady.json" for f in folders], snapshots):
        require(len(paths) >= 2 and len({p.read_bytes() for p in paths}) == len(paths))


def single_account_controls(waits, warmed, build):
    # These probes observe backend waits or pre-connect sockets. Never append
    # them to the normal TLS trials used by latency_gate.
    diagnostic = json.loads(waits.read_bytes())
    require(diagnostic["workers"] == 6 and not diagnostic["warmSockets"])
    require(diagnostic["networkLeaks"] == diagnostic["extra_sends"] == 0)
    require([r["parallel"] for r in diagnostic["samples"]] == [1, 10, 30])
    for sample in diagnostic["samples"]:
        require(sample["n"] == 60 and sample["mode"] == "B1")
        require(
            sum(sample["backend_state_counts"].values()) == sample["observations"] > 0
        )
    controls = []
    require(len({p.read_bytes() for p in warmed}) == len(warmed) >= 2)
    with stack.psycopg.connect(stack.dsn("postgres")) as db:
        for p in warmed:
            run = json.loads(p.read_bytes())
            require(
                run["build"] == build and run["workers"] == 6 and run["warmSockets"]
            )
            require(run["networkLeaks"] == run["extra_sends"] == 0)
            require(run["b1_stages"]["request_finished"]["n"] == 192)
            require(
                [(r["mode"], r["parallel"], r["n"]) for r in run["samples"]]
                == [(mode, n, 60) for mode in ("B1", "B3") for n in (1, 10, 30)]
            )
            run["b1_trace_ms"] = stage_samples(db, run)
            controls.append(run)
    return {"waits": diagnostic, "warmed": controls}


def validate_shared(runs):
    require(len(runs) >= 2)
    for run in runs:
        require(run.get("warmSockets") is False and run["accounts"] == ["member"])
        load = run["samples"][2]
        require(load["fresh"]["n"] == 20 and load["reused"]["n"] == 40)


def collect(args):
    distinct_runs(args.steady, args.https)
    base = stack.HERE.parent
    previous = read(base, "p0-financial-live")
    original = previous["build_sha256"]
    result = summarize(args, durable=True)
    digest = result["build_sha256"]
    require(read(args.before, "build")["build"] == original)
    require(result["previous_steady"] in previous["pg18_steady"])
    trials = result["pg18_steady"]
    require(
        all(
            r["workers"] == 6 and r["pool"] == 8 and r["plan"] == "auto"
            for group in trials
            for r in group
        )
    )
    require(sum(batch[0]["transport"] == "HTTPS edge" for batch in trials) >= 2)
    stats = stack.journal_counts()
    require(stats is not None and all(v == 0 for v in stats.values()))
    if args.shared:
        for folder in args.after:
            meta = read(folder, "build")
            require(meta["build"] == digest and meta["edge"] == result["edge_sha256"])
            require(meta["db"] == "pg18")
        validate_shared(result["https"])
        study = read(base, "p0-shared-study")
        require(study["transaction_detail"]["build"] == digest)
        require(study["transaction_detail"]["edge"] == result["edge_sha256"])
        require(study["diagnostic_only"] is True and study["after"]["build"] == digest)
        require(
            study["before"]["edge"] == study["after"]["edge"] == result["edge_sha256"]
        )
    result["journal"] = stats
    result["restart_before"] = drill(args.old_restart, "pg18", original, False)
    result["restart_after"] = {
        key: drill(folder, key, digest, True)
        for key, folder in zip(("pg16", "pg18"), args.restart, strict=True)
    }
    edge = result["edge_sha256"]
    result["diagnostics_only"] = {
        "before": diagnostics(args.waits[0], original, edge),
        "after": diagnostics(args.waits[1], digest, edge),
    }
    after = result["diagnostics_only"]["after"]
    require(all(r["durable_journal"] for r in after["runs"]))
    after["resources"] = read(args.waits[1], "resources")
    for r, info in zip(after["runs"], after["resources"], strict=True):
        require(info["users"] == r["users"] and info["n"] == r["n"])
        require(info["observed_calls"]["_confirm_pinned"] == r["n"])
        require(info["database"]["polls"] > 1)
    if args.pg_waits or args.warmed:
        require(args.pg_waits is not None and args.warmed)
        result["single_account_diagnostics"] = single_account_controls(
            args.pg_waits, args.warmed, result["ui_sha256"]
        )
    result["prior_digests"] = {"app": original, "commit": "83ab641b7945"}
    result["latency_gates"] = {
        "strict_p95_ms": 150,
        "https_30_ms": [
            batch[-1]["client"]["p95_ms"]
            for batch in result["pg18_steady"]
            if batch[0]["transport"] == "HTTPS edge"
        ],
        "matched_traces": sum(
            r["paired_ingress"] for batch in result["pg18_steady"] for r in batch
        ),
    }
    if args.shared:
        result["latency_gates"]["pg15_same_account_30_ms"] = [
            trial["samples"][2]["p95_ms"] for trial in result["https"]
        ]
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("before", type=Path)
    parser.add_argument("--old-faults", type=Path, required=True)
    parser.add_argument("--pg-waits", type=Path)
    parser.add_argument("--warmed", type=Path, nargs="+")
    parser.add_argument("--old-restart", type=Path, required=True)
    for key in ("restart", "waits", "https", "steady"):
        parser.add_argument(
            "--" + key,
            type=Path,
            nargs=2 if key in ("restart", "waits") else "+",
            required=True,
        )
    parser.set_defaults(profile=[], incomplete_steady=[])
    parser.add_argument("--extra-burst", type=Path, dest="after", nargs="+", default=[])
    parser.add_argument("--shared", action="store_true")
    args = parser.parse_args()
    result = collect(args)
    name = "p0-shared-live.json" if args.shared else "p0-queue-live.json"
    (stack.HERE.parent / name).write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n",
        encoding="utf8",
        newline="\n",
    )
    print(result["latency_gates"])
    if not result["b1_latency"]["passed"]:
        print(result["b1_latency"])
        raise SystemExit(2)
