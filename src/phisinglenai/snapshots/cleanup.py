"""One-shot worker for expired snapshots and interrupted HTML publications."""

import argparse
from itertools import batched
import os
from pathlib import Path
import time

import psycopg
from sqlalchemy.exc import SQLAlchemyError

from phisinglenai.persistence import Database
from .storage import PrivateStore, _lock_key


def purge_expired(db: Database, store: PrivateStore, *, limit: int = 100) -> int:
    """Remove expired files before detaching references. A crash is safe to retry."""
    if limit <= 0:
        raise ValueError("limit must be positive")
    count = 0
    with db.connect() as conn:
        rows = conn.execute(
            """SELECT id, object_uri FROM app.snapshot
               WHERE expires_at <= statement_timestamp() AND object_uri IS NOT NULL
               ORDER BY expires_at, id LIMIT %s FOR UPDATE SKIP LOCKED""",
            (limit,),
        ).fetchall()
        for key, ref in rows:
            if ref != store.ref_for(key):
                raise OSError("Snapshot reference mismatch")
            store.delete(ref)
            conn.execute("UPDATE app.snapshot SET object_uri = NULL WHERE id = %s", (key,))
            count += 1
    return count


def purge_orphans(
    db: Database, store: PrivateStore, *, lease_seconds: int = 30, limit: int = 100
) -> int:
    """Sweep old, unpublished files. Publishers lock and verify before committing."""
    if limit <= 0 or lease_seconds <= 0:
        raise ValueError("limit and lease must be positive")
    cutoff = time.time() - max(3600, 2 * lease_seconds)
    count = 0
    for keys in batched(store.older_than(cutoff), 100):
        with db.connect() as conn:
            # Skip known rows using the primary key before taking any advisory locks.
            known = {row[0] for row in conn.execute(
                "SELECT id FROM app.snapshot WHERE id = ANY(%s)", (list(keys),)
            )}
            for key in keys:
                if key in known:
                    continue
                locked = conn.execute(
                    "SELECT pg_try_advisory_xact_lock(%s)", (_lock_key(key),)
                ).fetchone()[0]
                if not locked or not store.is_older(key, cutoff):
                    continue
                ref = store.ref_for(key)
                # A publisher may have committed between the first check and our lock.
                # Re-read under READ COMMITTED, also protecting unexpected legacy refs.
                if conn.execute(
                    "SELECT 1 FROM app.snapshot WHERE id = %s OR object_uri = %s", (key, ref)
                ).fetchone():
                    continue
                store.delete(ref)
                count += 1
                if count == limit:
                    return count
    return count


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=os.getenv("SNAPSHOT_ROOT"))
    parser.add_argument("--limit", type=int, default=100, help="Max deletions per category")
    args = parser.parse_args()
    dsn = os.getenv("SNAPSHOT_CLEANUP_DATABASE_URL")
    if not dsn:
        parser.error("Set the dedicated SNAPSHOT_CLEANUP_DATABASE_URL")
    if not args.root or not args.root.is_absolute() or not (args.root / "v1").is_dir():
        parser.error("Expected an existing absolute snapshot root")
    try:
        lease = int(os.environ.get("IDEMPOTENCY_LEASE_SECONDS", "30"))
        if lease <= 0 or args.limit <= 0:
            raise ValueError
    except ValueError:
        parser.error("Expected a positive lease and limit")
    db = Database(dsn, pool_size=1)
    try:
        store = PrivateStore(args.root)
        expired = purge_expired(db, store, limit=args.limit)
        orphaned = purge_orphans(db, store, lease_seconds=lease, limit=args.limit)
        print(f"expired={expired} orphaned={orphaned}")
    except (OSError, psycopg.Error, SQLAlchemyError, ValueError):
        parser.exit(1, "Snapshot cleanup failed. Check storage and database access.\n")
    finally:
        db.close()


if __name__ == "__main__":
    main()
