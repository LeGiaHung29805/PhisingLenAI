"""Only counters, phase means and database wait states leave the replay folder."""

import json
from collections import Counter
from statistics import mean

from proof import burst, require


def profile(folder):
    rows = burst(folder)
    workers = [
        [json.loads(line) for line in path.read_text(encoding="ascii").splitlines()]
        for path in folder.glob("worker-*.jsonl")
    ]
    n = rows[0].get("workers", len(workers))
    require(n == len(workers) and all(len(w) * n == 384 for w in workers))
    result = {"processes": n, "accounts": rows[0].get("users"), "b1": []}
    # Each group of 12 requests is split evenly by the replay router.
    # Terminal callbacks write the samples after response start. The
    # boundary estimates below never replace the client's p95.
    for i, header in enumerate(rows[:3]):
        offset = (12 + i * 60) // n
        slices = [w[offset : offset + 60 // n] for w in workers]
        batch = [entry for worker in slices for entry in worker]
        require(len(batch) == 60)
        p = header["concurrency"]
        report = {
            "parallel": p,
            "p95_ms": header["p95_ms"],
            "mean": {
                key: round(mean(r.get(key, 0) if key == "ping" else r[key] for r in batch), 2)
                for key in (
                    "checkout_n",
                    "statements_n",
                    "pool",
                    "ping",
                    "checkout",
                    "statements",
                    "sql_principal",
                    "sql_deployment",
                    "sql_snapshot_row",
                    "score",
                    "readback",
                    "business_cpu",
                    "respond",
                    "total",
                )
            },
        }
        path = folder / f"pg-{p}.json"
        if path.exists():
            samples = json.loads(path.read_bytes())
            waits = Counter()
            for poll in samples:
                for state, kind, event, count, _ in poll:
                    waits[" / ".join([state, kind or "-", event or "-"])] += count
            report["pg_polls"] = len(samples)
            report["pg_observations"] = dict(waits)
            report["cpu_core_per_worker"] = sorted(
                [
                    round(
                        (max(r["cpu_end"] for r in w) - min(r["cpu_start"] for r in w))
                        / (max(r["start"] + r["total"] for r in w) - min(r["start"] for r in w)),
                        2,
                    )
                    for w in slices
                ]
            )
        result["b1"].append(report)
    return result


def stage_samples(db, run):
    """Identify an intact 192-request replay by its stage averages. Return no identifiers."""
    from itertools import groupby

    rows = db.execute("""
        WITH firsts AS (
            SELECT t.attempt_id,t.occurred_at AS started FROM app.trace_event t
            JOIN app.assessment a ON a.trace_id=t.trace_id
            WHERE a.mode='B1' AND t.env='replay' AND t.stage='request_received'
            ORDER BY started DESC LIMIT 5000
        ), boundaries AS (
            SELECT *, started-lag(started) OVER (ORDER BY started)>interval '2 seconds' AS boundary FROM firsts
        ), grouped AS (
            SELECT *,sum(coalesce(boundary::int,1)) OVER (ORDER BY started) AS grp FROM boundaries
        )
        SELECT grp,g.started,array_agg(t.stage ORDER BY t.seq),
          array_agg(extract(epoch from t.occurred_at-g.started)*1000 ORDER BY t.seq),
          max(t.duration_ms) FILTER (WHERE t.stage='request_finished')
        FROM grouped g JOIN app.trace_event t USING(attempt_id)
        GROUP BY grp,g.started,g.attempt_id
        ORDER BY grp,g.started,g.attempt_id
    """).fetchall()
    valid = []
    for _, batch in groupby(rows, key=lambda x: x[0]):
        data = list(batch)
        if len(data) != 192 or any(r[4] is None or len(r[2]) != 11 for r in data):
            continue
        if (
            abs(mean(r[4] for r in data) - run["b1_stages"]["request_finished"]["mean_duration_ms"])
            > 0.0051
        ):
            continue
        labels = [
            "access",
            "claim",
            "snapshot",
            "bundle",
            "inference",
            "evidence",
            "route",
            "persist",
            "complete",
            "readback",
        ]
        samples = []
        for _, _, names, at, ms in data:
            require(
                names
                == [
                    "request_received",
                    "access_checked",
                    "idempotency_checked",
                    "snapshot_checked",
                    "bundle_selected",
                    "inference_finished",
                    "evidence_checked",
                    "route_decided",
                    "assessment_committed",
                    "idempotency_checked",
                    "request_finished",
                ]
            )
            samples.append(
                {"duration": ms, **{label: float(at[i + 1] - at[i]) for i, label in enumerate(labels)}}
            )
        if any(
            abs(mean(r[name] for r in samples) - run["b1_stages"][stage]["mean_delta_ms"]) > 0.0051
            for name, stage in [
                ("access", "access_checked"),
                ("persist", "assessment_committed"),
                ("evidence", "evidence_checked"),
                ("readback", "request_finished"),
            ]
        ):
            continue

        def averages(cases):
            return {k: round(mean(row[k] for row in cases), 2) for k in cases[0]}

        by_parallel = {}
        for i, parallel in enumerate([1, 10, 30]):
            part = sorted(samples[12 + 60 * i : 72 + 60 * i], key=lambda r: r["duration"])
            by_parallel[str(parallel)] = {
                "n": len(part),
                "server_p95_ms": part[56]["duration"],
                "mean_ms": averages(part),
                "slowest_six_mean_ms": averages(part[-6:]),
            }
        valid.append(by_parallel)
    require(len(valid) == 1)
    return valid[0]
