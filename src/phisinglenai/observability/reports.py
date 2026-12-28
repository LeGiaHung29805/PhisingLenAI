"""Delayed-label reports. No feedback, research tables, raw answers, HTML or interactive re-scoring."""

from collections import Counter, defaultdict
from datetime import UTC, timedelta
from math import ceil, log
from random import Random
from statistics import median

from sqlalchemy import text

from .projection import MAX_ATTEMPTS, safe_version
from .rollups import ratio

MIN_OWNERS = 5
BOOTSTRAPS = 1000
SEED = 11036


def _class_metrics(tp, fp, tn, fn):
    pos = ratio(2 * tp, 2 * tp + fp + fn)
    neg = ratio(2 * tn, 2 * tn + fp + fn)
    return {
        "recall": ratio(tp, tp + fn),
        "fpr": ratio(fp, fp + tn),
        "macro_f1": (pos + neg) / 2
        if tp + fn and fp + tn and pos is not None and neg is not None
        else None,
    }


def _index(score, label, threshold):
    return (0 if label else 1) if score >= threshold else (3 if label else 2)


def _confidence(groups):
    """Resample whole independent groups; never treat correlated rows as i.i.d."""
    if len(groups) < 10:
        return None
    random = Random(SEED)
    results = defaultdict(list)
    for _ in range(BOOTSTRAPS):
        tp = fp = tn = fn = 0
        for group in random.choices(groups, k=len(groups)):
            tp += group[0]
            fp += group[1]
            tn += group[2]
            fn += group[3]
        for key, value in _class_metrics(tp, fp, tn, fn).items():
            if value is not None:
                results[key].append(value)
    intervals = {}
    for key in ("recall", "fpr", "macro_f1"):
        values = sorted(results[key])
        n = len(values)
        intervals[key] = [values[ceil(0.025 * n) - 1], values[ceil(0.975 * n) - 1]] if n >= 950 else None
    return intervals


def quality(labels, threshold):
    n = len(labels)
    by_group = defaultdict(lambda: [0, 0, 0, 0])
    bins = [[] for _ in range(10)]
    ordered = defaultdict(list)
    brier = 0.0
    for score, truth, group in labels:
        if threshold is not None:
            by_group[group][_index(score, truth, threshold)] += 1
        bins[min(int(score * 10), 9)].append(score - int(truth))
        brier += (score - int(truth)) ** 2
        ordered[score].append(int(truth))
    # Stepwise precision-recall area (average precision), all ties move together.
    tp = seen = 0
    area = 0.0
    for score, truths in sorted(ordered.items(), reverse=True):
        hits = sum(truths)
        tp += hits
        seen += len(truths)
        area += hits * tp / seen
    grouped = [by_group[k] for k in sorted(by_group)]
    totals = [sum(g[i] for g in grouped) for i in range(4)]
    return {
        **_class_metrics(*totals),
        "ci95": _confidence(grouped),
        "tp": totals[0] if grouped else None,
        "fp": totals[1] if grouped else None,
        "tn": totals[2] if grouped else None,
        "fn": totals[3] if grouped else None,
        "pr_auc": ratio(area, tp) if tp < n else None,
        "brier": ratio(brier, n),
        "ece": ratio(sum(abs(sum(b)) for b in bins), n),
    }


def stability(scores, reference):
    """PSI for ten fixed probability intervals, with Jeffreys smoothing in both samples."""
    if not scores or not reference or len(reference) != 10 or sum(reference) <= 0:
        return None
    bins = Counter(min(int(x * 10), 9) for x in scores)
    total = sum(reference)
    divergence = 0.0
    for i, num in enumerate(reference):
        a = (num + 0.5) / (total + 5)
        b = (bins[i] + 0.5) / (len(scores) + 5)
        divergence += (b - a) * log(b / a)
    return divergence


def _publishable(rows, threshold):
    # Suppress the entire slice, including complementary totals. Partition by UTC day to
    # protect against subtraction of adjacent windows and by cell, not number of requests.
    cells = defaultdict(set)
    for r in rows:
        truth = r["is_phishing"]
        outcome = (
            "unlabelled"
            if truth is None
            else _index(float(r["p1"]), truth, threshold)
            if threshold is not None
            else truth
        )
        cells[(r["day"], outcome, r["dom"])].add(r["owner_id"])
    return bool(cells) and all(len(owners) >= MIN_OWNERS for owners in cells.values())


def report(conn, env, start, end, now, *, mode=None, version=None):
    rows = (
        conn.execute(
            text("""
        SELECT a.mode,a.bundle_id,a.p1,a.owner_id,(a.created_at AT TIME ZONE 'UTC')::date AS day,
               (s.coverage->'dom'='true'::jsonb) AS dom,
               l.is_phishing,l.adjudicated_at,l.group_digest,
               ref.reference_version,ref.threshold,ref.dom_share,ref.bins
          FROM app.assessment a JOIN app.snapshot s ON s.id=a.snapshot_id
          LEFT JOIN app.reviewed_outcome l ON l.assessment_id=a.id
               AND l.adjudicated_at>=a.created_at AND l.adjudicated_at<=:now
               AND l.reviewer_id<>a.owner_id AND l.verifier_id<>a.owner_id
          LEFT JOIN app.drift_reference ref ON ref.bundle_id=a.bundle_id AND ref.frozen_at<=a.created_at
         WHERE a.created_at>=:start AND a.created_at<:end
           AND (CAST(:mode AS text) IS NULL OR a.mode=:mode)
           AND (CAST(:version AS text) IS NULL OR a.bundle_id=:version)
         ORDER BY a.created_at,a.id LIMIT 10001
    """),
            dict(now=now, start=start, end=end, mode=mode, version=version),
        )
        .mappings()
        .all()
    )
    groups = defaultdict(list)
    for r in rows:
        groups[(r["mode"], r["bundle_id"], r["reference_version"])].append(r)
    results = []
    hidden = False
    truncated = len(rows) > MAX_ATTEMPTS
    for (engine, bundle, baseline), group in groups.items():
        first = group[0]
        threshold = float(first["threshold"]) if first["threshold"] is not None else None
        if truncated or not safe_version(bundle) or not _publishable(group, threshold):
            hidden = True
            continue
        labels = [
            (float(r["p1"]), r["is_phishing"], r["group_digest"])
            for r in group
            if r["is_phishing"] is not None
        ]
        ages = [
            (now - r["adjudicated_at"]).total_seconds() / 86400 for r in group if r["adjudicated_at"]
        ]
        dom = [r["dom"] for r in group if r["dom"] is not None]
        dom_rate = ratio(sum(dom), len(dom))
        results.append(
            {
                "mode": engine,
                "bundle": bundle,
                "reference": safe_version(baseline),
                "threshold": threshold,
                "n": len(group),
                "labelled": len(labels),
                "coverage": ratio(len(labels), len(group)),
                "groups": len({item[2] for item in labels}),
                "median_label_age_days": median(ages) if ages else None,
                "psi": stability([float(r["p1"]) for r in group], first["bins"]),
                "dom_rate": dom_rate,
                "dom_delta": dom_rate - float(first["dom_share"])
                if dom_rate is not None and first["dom_share"] is not None
                else None,
                **quality(labels, threshold),
            }
        )
    return {
        "env": env,
        "start": start,
        "end": end,
        "as_of": now,
        "items": results,
        "suppressed": hidden,
        "partial": truncated,
        "min_owners": MIN_OWNERS,
        "method": "GROUP_BOOTSTRAP_95",
        "resamples": BOOTSTRAPS,
        "seed": SEED,
        "units": "PROPORTION",
    }


def runs(conn):
    rows = conn.execute(
        text("""
        SELECT r.run_id,r.bundle_id,b.feature_schema,r.data_card,r.recall,r.fpr,r.coverage
          FROM app.run_card r JOIN app.model_bundle b ON b.id=r.bundle_id
         ORDER BY r.published_at DESC,r.run_id DESC LIMIT 2001
    """)
    )
    return {
        "items": [
            {
                "run_id": r.run_id,
                "bundle": safe_version(r.bundle_id),
                "schema": safe_version(r.feature_schema) or "UNKNOWN",
                "data_card": r.data_card,
                "metrics": dict(recall=r.recall, fpr=r.fpr, coverage=r.coverage),
            }
            for r in rows
        ]
    }


def knowledge_gaps(conn, env, now):
    """Closed operational codes only, with no totals, individual drilldown, or context data."""
    end = now.astimezone(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
    start = end - timedelta(days=7)
    rows = conn.execute(
        text("""
        SELECT (e.occurred_at AT TIME ZONE 'UTC')::date AS day,a.release_id,e.reason_code,
               count(DISTINCT e.attempt_id) AS n
          FROM app.trace_event e JOIN app.assessment a ON a.trace_id=e.root_trace_id
         WHERE e.env=:env AND e.schema_version=1 AND e.stage='kb_lookup'
           AND e.occurred_at>=:start AND e.occurred_at<:end AND e.ingested_at<=:now
           AND e.reason_code IN ('MISS','HINT','REVOKED','ERROR')
           AND EXISTS (SELECT FROM app.trace_event z WHERE z.env=e.env AND z.schema_version=1
                        AND z.attempt_id=e.attempt_id AND z.stage='request_finished'
                        AND z.status='OK' AND z.ingested_at<=:now)
           AND (EXISTS (SELECT FROM app.ops_context_reply c WHERE c.attempt_id=e.attempt_id)
                OR (e.data_redacted='{"operation":"verify_answer"}'::jsonb
                    AND NOT EXISTS (SELECT FROM app.trace_event z WHERE z.env=e.env
                         AND z.attempt_id=e.attempt_id AND z.stage='idempotency_checked'
                         AND z.reason_code='REPLAY')))
         GROUP BY 1,2,3 HAVING count(DISTINCT a.owner_id)>=:k
         ORDER BY 1 DESC,4 DESC,2,3 LIMIT 101
    """),
        dict(env=env, start=start, end=end, now=now, k=MIN_OWNERS),
    ).all()
    return {
        "start": start,
        "end": end,
        "as_of": now,
        "min_owners": MIN_OWNERS,
        "partial": len(rows) > 100,
        "items": [
            {
                "day": r.day.isoformat(),
                "release": r.release_id,
                "reason": r.reason_code,
                "minimum": r.n // MIN_OWNERS * MIN_OWNERS,
            }
            for r in rows[:100]
            if safe_version(r.release_id)
        ],
    }
