"""Short local queue cycle. No remote dispatch and no privileges outside cleanup."""

import json
import os
import time
from pathlib import Path

import psycopg
from phisinglenai.persistence.history import sweep_history

from phisinglenai.snapshots.storage import PrivateStore
from phisinglenai.verification.cleanup import deliver


def drain(db, store, *, limit=100):
    report = sweep_history(db, store)
    report.update(applied=0, stale=0, failed=0)
    for _ in range(limit):
        status = deliver(db)
        if not status:
            break
        report[status] += 1
    pending, blocked = db.execute("""
        SELECT count(*),count(*) FILTER(WHERE attempts>=5)
          FROM app.context_outbox WHERE delivered_at IS NULL
    """).fetchone()
    report.update(pending=pending, blocked=blocked)
    report["ok"] = not (blocked or report["failed"] or report["object_errors"])
    return report


def main():
    home = Path(os.environ["PLA_HOME"])
    store = PrivateStore(Path(os.environ["SNAPSHOT_ROOT"]))
    while True:
        try:
            with psycopg.connect(
                os.environ["CLEANUP_DATABASE_URL"],
                connect_timeout=3,
                options="-c statement_timeout=5000",
                autocommit=True,
            ) as db:
                status = drain(db, store)
        except (psycopg.Error, ValueError, OSError):
            status = {"ok": False}
        status["at"] = time.time()
        tmp = home / "queue.tmp"
        tmp.write_text(json.dumps(status), encoding="utf8")
        tmp.replace(home / "queue.json")
        if status.get("pending") or not status["ok"] or status.get("applied") or status.get("stale"):
            print(json.dumps(status), flush=True)
        # Back off on failures and empty polls. A full, healthy batch may continue.
        time.sleep(1 if status["ok"] and status["applied"] + status["stale"] >= 100 else 30)


if __name__ == "__main__":
    main()
