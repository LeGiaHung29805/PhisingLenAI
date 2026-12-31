"""Measure active PostgreSQL backends during B1 on the private replay cluster.
Sample state and SQL families only. Never fetch SQL, binds, backend IDs or user data.
"""

import subprocess
import time
from collections import Counter

import stack
from proof import require

ACTIVITY = """
SELECT statement_timestamp(),state,coalesce(wait_event_type,'-'),coalesce(wait_event,'-'),
       CASE
         WHEN query ILIKE 'COMMIT%' THEN 'commit'
         WHEN query LIKE '%%snapshot_row%%' THEN 'insert'
         WHEN query LIKE '%%app.request_quota%%' THEN 'quota'
         WHEN query LIKE '%%app.deployment%%' THEN 'deployment'
         WHEN query LIKE '%%app.assessment_manifest%%' THEN 'manifest'
         WHEN query LIKE '%%app.trace_event%%' OR query LIKE '%%app.ops_ingress%%' THEN 'trace'
         WHEN query LIKE '%%app.principal%%' THEN 'identity'
         WHEN query LIKE '%%app.idempotency%%' THEN 'idempotency'
         ELSE 'other' END,
       count(*),round(max(1000*extract(epoch FROM (statement_timestamp()-state_change))),1)
FROM pg_stat_activity
WHERE datname=current_database() AND backend_type='client backend' AND state<>'idle'
  AND usename='webapp'
GROUP BY 1,2,3,4,5
"""


def collect(db):
    observations = []
    with subprocess.Popen(
        ["node", stack.HERE / "probe.mjs"],
        cwd=stack.HERE,
        env=stack.env(PLA_LOAD="1", PLA_WAIT_DIAGNOSTIC="1"),
    ) as proc:
        while proc.poll() is None:
            observations.extend(db.execute(ACTIVITY).fetchall())
            time.sleep(0.004)
        require(proc.returncode == 0)
    return observations


def main():
    stack.wait_for_capacity(False)
    before = stack.ledger()
    with stack.psycopg.connect(stack.dsn("postgres"), autocommit=True) as db:
        since = db.execute("SELECT clock_timestamp()").fetchone()[0]
        events = collect(db)
        slots = db.execute(
            """
          SELECT min(t.occurred_at) FILTER(WHERE t.stage='request_received') AS first,
                 max(t.occurred_at) FILTER(WHERE t.stage='request_finished') AS last
            FROM app.trace_event t JOIN app.assessment a ON a.trace_id=t.trace_id
            WHERE t.env='replay' AND t.occurred_at >= %s AND a.mode='B1'
            GROUP BY t.attempt_id ORDER BY first
        """,
            (since,),
        ).fetchall()
    require(stack.ledger() == before and len(slots) == 192 and all(a and b for a, b in slots))
    name = f"waits-{len(stack.PUBLIC['ports'])}.json"
    report = stack.read(name)
    require([s["parallel"] for s in report["samples"]] == [1, 10, 30] and not report["networkLeaks"])
    for i, item in enumerate(report["samples"]):
        group = slots[12 + i * 60 : 72 + i * 60]
        start, stop = group[0][0], max(b for _, b in group)
        subset = [e for e in events if start <= e[0] <= stop]
        counts = Counter()
        peaks = Counter()
        for _, state, kind, event, category, n, age in subset:
            key = f"{state}/{kind}/{event}/{category}"
            counts[key] += n
            peaks[key] = max(peaks[key], float(age))
        item.update(
            observations=sum(counts.values()),
            polls_with_activity=len({s[0] for s in subset}),
            backend_state_counts=dict(counts.most_common()),
            max_state_age_ms=dict(peaks),
        )
        require(item["observations"] > 0)
    report["extra_sends"] = 0
    stack.write(name, report)
    print("Verified B1 SQL samples, no new reservations or calls")


if __name__ == "__main__":
    main()
