"""Test planner statistics on small, infrequently modified replay tables."""

from pathlib import Path
from time import perf_counter_ns

import stack
from proof import require

from phisinglenai.assessment.service import select_deployment
from phisinglenai.persistence import Database

TABLES = (
    "deployment",
    "principal",
    "role_grant",
    "source",
    "model_bundle",
    "knowledge_release",
    "knowledge_control",
    "context_code",
    "question",
    "knowledge_item",
    "preference",
)


def timings():
    db = Database(stack.dsn("webapp"), pool_size=1)
    samples = []
    try:
        with db.engine.connect() as conn:
            for n in range(112):
                with conn.begin():
                    start = perf_counter_ns()
                    first = select_deployment(conn, "B1")
                    locked = select_deployment(conn, "B1", lock=True)
                    current = select_deployment(conn, "B1")
                    ms = (perf_counter_ns() - start) / 1e6
                    require(first and first == locked == current)
                if n >= 12:
                    samples.append(ms)
    finally:
        db.close()
    samples.sort()
    return {"n": len(samples), "p50_ms": round(samples[49], 3), "p95_ms": round(samples[94], 3)}


def refresh():
    before = timings()
    with stack.psycopg.connect(stack.dsn("postgres")) as db:
        require(
            Path(db.execute("SHOW data_directory").fetchone()[0]).resolve()
            == (stack.HOME / "pg").resolve()
        )
        rows = db.execute(
            """SELECT c.relname,reltuples FROM pg_class c JOIN pg_namespace s ON c.relnamespace=s.oid
         WHERE nspname='app' AND relkind='r' AND c.relname=ANY(%s)""",
            (list(TABLES),),
        ).fetchall()
        require(len(rows) == len(TABLES))
        missing = [t for t, estimate in rows if estimate < 0]
        db.execute("SET LOCAL lock_timeout='500ms'")
        for table in missing:
            db.execute(stack.sql.SQL("ANALYZE app.{}").format(stack.sql.Identifier(table)))
    return {"updated": sorted(missing), "before": before, "after": timings()}


if __name__ == "__main__":
    report = refresh()
    print(report)
    if report["updated"]:
        stack.write("plan-statistics.json", report)
