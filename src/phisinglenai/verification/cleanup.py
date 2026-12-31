"""Run hourly and on restart with a dedicated worker login. No network dispatch."""
import json
import os
from pathlib import Path
from uuid import uuid4

import psycopg
from psycopg.rows import dict_row

from phisinglenai.persistence.history import sweep_history
from phisinglenai.snapshots.storage import PrivateStore

from .service import erase


def expire(db, limit):
    """Lock sessions before touching their proposals, like the API. Repair old P0 tombstones."""
    with db.transaction(), db.cursor(row_factory=dict_row) as cur:
        cur.execute("SET LOCAL lock_timeout='1s'")
        expired = cur.execute("""
            SELECT s.id,s.revision,NULL AS release_id,s.state FROM app.verification_session s
            WHERE (s.state<>'EXPIRED' AND s.expires_at<=clock_timestamp())
               OR (s.state='EXPIRED' AND NOT EXISTS (
                   SELECT 1 FROM app.context_outbox o WHERE o.session_id=s.id AND o.kind='PURGE'))
            ORDER BY s.expires_at,s.id LIMIT %s FOR UPDATE OF s SKIP LOCKED
        """, (limit,)).fetchall()
        for row in expired:
            erase(cur, row, "RECONCILE" if row["state"] == "EXPIRED" else "TTL", uuid4())
        cur.execute("""
            WITH stale AS (
                SELECT s.id FROM app.verification_session s
                JOIN app.context_proposal p ON s.id=p.session_id
                WHERE p.expires_at<=clock_timestamp()
                ORDER BY p.expires_at LIMIT %s FOR UPDATE OF s SKIP LOCKED
            )
            DELETE FROM app.context_proposal p USING stale
            WHERE p.session_id=stale.id AND p.expires_at<=clock_timestamp()
        """, (limit,))
        return len(expired), cur.rowcount


def _apply(cur, event):
    # The only downstream state in M7 is this local cache fence. A future
    # external consumer must deduplicate event_id independently of the ACK.
    if event["kind"] != "PURGE" and cur.execute("""
        SELECT 1 FROM app.context_outbox WHERE session_id=%s
        AND (kind='PURGE' OR revision>%s) LIMIT 1
    """, (event["session_id"], event["revision"])).fetchone():
        return False
    cur.execute("""
        INSERT INTO app.context_watermark AS w(session_id,event_id,revision,purged)
        VALUES (%(session_id)s,%(event_id)s,%(revision)s,%(kind)s='PURGE')
        ON CONFLICT (session_id) DO UPDATE SET
            event_id=excluded.event_id,revision=excluded.revision,purged=excluded.purged
        WHERE NOT w.purged AND w.event_id<>excluded.event_id
            AND (excluded.purged OR w.revision<excluded.revision)
    """, event)
    return cur.rowcount == 1


def deliver(db):
    """One atomic claim, effect and ACK. Lost connection releases the row for retry."""
    with db.transaction(), db.cursor(row_factory=dict_row) as cur:
        cur.execute("SET LOCAL lock_timeout='1s'")
        event = cur.execute("""
            SELECT event_id,session_id,revision,kind FROM app.context_outbox
            WHERE delivered_at IS NULL AND attempts<5 AND available_at<=clock_timestamp()
            ORDER BY (kind='PURGE') DESC,revision DESC,event_id
            LIMIT 1 FOR UPDATE SKIP LOCKED
        """).fetchone()
        if not event:
            return None
        try:
            with db.transaction():
                changed = _apply(cur, event)
                cur.execute("""
                    UPDATE app.context_outbox SET delivered_at=clock_timestamp() WHERE event_id=%s
                """, (event["event_id"],))
            return "applied" if changed else "stale"
        except (psycopg.Error, OSError):
            cur.execute("""
                UPDATE app.context_outbox SET attempts=attempts+1,
                    available_at=clock_timestamp()+make_interval(secs=>power(2,attempts))
                WHERE event_id=%s
            """, (event["event_id"],))
            return "failed"


def sweep(db, limit=100):
    if not 1 <= limit <= 1000:
        raise ValueError("Expected a bounded batch")
    sessions, proposals = expire(db, limit)
    stats = dict(sessions=sessions, proposals=proposals, applied=0, stale=0, failed=0)
    for _ in range(limit):
        result = deliver(db)
        if not result:
            break
        stats[result] += 1
    with db.transaction(), db.cursor(row_factory=dict_row) as cur:
        stats.update(cur.execute("""
            SELECT count(*) AS pending,count(*) FILTER (WHERE attempts>=5) AS blocked
            FROM app.context_outbox WHERE delivered_at IS NULL
        """).fetchone())
    return stats


def main():
    try:
        with psycopg.connect(os.environ["CLEANUP_DATABASE_URL"], connect_timeout=3,
                             autocommit=True) as db:
            root = os.getenv("SNAPSHOT_ROOT")
            store = None
            if root:
                path = Path(root)
                if not path.is_absolute() or not (path / "v1").is_dir():
                    raise ValueError("Expected an existing private storage root")
                store = PrivateStore(path)
            history = sweep_history(db, store)
            stats = {**history, **sweep(db)}
    except (KeyError, OSError, psycopg.Error, ValueError):
        raise SystemExit("Context cleanup unavailable") from None
    print(json.dumps(stats))
    return int(bool(stats["blocked"] or stats["failed"] or stats["object_errors"]))


if __name__ == "__main__":
    raise SystemExit(main())
