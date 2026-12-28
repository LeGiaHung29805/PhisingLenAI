"""Named numerators/denominators. Quantiles use the nearest observed rank, never p95 of p95."""

from collections import Counter
from math import ceil

from .projection import ANALYSIS, Projection
from .service import _STAGES


def ratio(n, d):
    return n / d if d else None


def latency(values) -> dict:
    series = sorted(v for v in values if v is not None)
    return {
        "n": len(series),
        **{
            f"p{p}_ms": series[ceil(len(series) * p / 100) - 1] if series else None for p in (50, 95, 99)
        },
    }


def counts(values) -> list[dict]:
    return [
        {"code": code, "n": n}
        for code, n in sorted(
            Counter(v for v in values if v).items(), key=lambda item: (-item[1], item[0])
        )
    ]


def _http(attempts):
    done = [r for r in attempts if r["http_status"] is not None]
    failures = sum(r["http_status"] >= 500 for r in done)
    return {
        "requests": len(attempts),
        "completed": len(done),
        "missing_terminal": len(attempts) - len(done),
        "errors_5xx": failures,
        "rate_5xx": ratio(failures, len(done)),
        "errors_4xx": sum(400 <= r["http_status"] < 500 for r in done),
        "throttled": sum(r["http_status"] == 429 for r in done),
        "latency": latency(r["duration_ms"] for r in done),
    }


def traffic(data: Projection, start, end) -> dict:
    product = [a for a in data.attempts if a.product]
    received = [a for a in product if a.entry["received"]]
    requests = [a.entry for a in received if a.entry["operation"] != "analyze_item"]
    items = [a.entry for a in received if a.entry["operation"] == "analyze_item"]
    analyses = [a.entry for a in received if a.entry["operation"] in ANALYSIS]
    commits = [a for a in received if a.committed_at and a.entry["operation"] in ANALYSIS]
    complete = sum(a.entry["complete"] for a in received)
    # Bucket by receipt, so an attempt contributes to exactly one point.
    step = (end - start) / 12
    buckets = [[] for _ in range(12)]
    for r in requests:
        buckets[min(11, max(0, int((r["occurred_at"] - start) / step)))].append(r)
    modes = []
    for mode in ("B1", "B3", "B4"):
        sample = [a for a in commits if a.entry["mode"] == mode]
        modes.append(
            {
                "mode": mode,
                **latency(
                    max(0, round((a.committed_at - a.entry["occurred_at"]).total_seconds() * 1000))
                    for a in sample
                ),
            }
        )
    measured = {stage: [] for stage in _STAGES}
    for attempt in received:
        if attempt.entry["operation"] in ANALYSIS:
            for event in attempt.events:
                if event["stage"] in measured and event["duration_ms"] is not None:
                    measured[event["stage"]].append(event["duration_ms"])
    result = _http(requests)
    return {
        **result,
        "p95_ms": result["latency"]["p95_ms"],
        "attempts": len(received),
        "complete": complete,
        "completeness": ratio(complete, len(received)),
        "orphans": len(product) - len(received),
        "invalid": data.invalid,
        "truncated": data.truncated,
        "partial": bool(data.invalid or data.truncated or len(product) != complete),
        "low_volume": result["completed"] < 100,
        "errors_before_p1": sum(r["before_p1"] for r in analyses),
        "failures_before_p1": sum(r["before_p1"] and r["http_status"] >= 500 for r in analyses),
        "commits": len(commits),
        "items": _http(items),
        "item_degraded": sum(a["status"] == "DEGRADED" for a in items),
        "replayed": sum(r["claim"] == "REPLAY" for r in analyses),
        "modes": modes,
        "operations": [
            {"operation": op, **_http([r for r in requests if r["operation"] == op])}
            for op in sorted({r["operation"] for r in requests})
        ],
        "timeline": [{"at": start + i * step, **_http(rows)} for i, rows in enumerate(buckets)],
        "stage_latency": [{"stage": name, **latency(measured[name])} for name in sorted(measured)],
        "reasons": counts(r["reason_code"] for r in analyses if r["reason_code"] != "OK"),
        "stages": counts(r["stage"] for r in analyses if r["before_p1"]),
        "evidence": counts(v for a in received for v in a.values("evidence_checked")),
        "claims": counts(a.entry["claim"] for a in received),
    }
