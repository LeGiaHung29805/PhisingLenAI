"""Local, bounded failover for validated trace events. Never stores HTTP bodies."""

import json
import os
import sqlite3
from contextlib import closing, contextmanager
from datetime import UTC, datetime
from pathlib import Path
from threading import Event, Thread
from time import time
from uuid import UUID, uuid4

LIMIT = 8192
RETENTION = 30 * 86400
KEYS = {
    "schema_version",
    "env",
    "occurred_at",
    "event_id",
    "trace_id",
    "root_trace_id",
    "attempt_id",
    "seq",
    "span_id",
    "parent_span_id",
    "stage",
    "status",
    "reason_code",
    "duration_ms",
    "data_redacted",
}


class Unavailable(RuntimeError):
    """Neither PostgreSQL nor the private journal acknowledged the write."""


def checked(env, kind, items, decision):
    from .projection import safe_refs, safe_version
    from .service import _validate

    if kind not in ("ingress", "events") or not 1 <= len(items) <= 128:
        raise ValueError
    first = items[0]
    if kind == "ingress" and (len(items) != 1 or first["stage"] != "request_received"):
        raise ValueError
    last = 0
    for item in items:
        if set(item) != KEYS or item["env"] != env or item["schema_version"] != 1:
            raise ValueError
        if item["stage"] == "assessment_committed":
            raise ValueError
        for key in ("attempt_id", "trace_id", "event_id", "root_trace_id"):
            if key == "root_trace_id" and item[key] is None:
                continue
            item[key] = UUID(str(item[key]))
        if (
            item["attempt_id"] != first["attempt_id"]
            or item["trace_id"] != first["trace_id"]
        ):
            raise ValueError
        if type(item["seq"]) is not int or item["seq"] <= last:
            raise ValueError
        last = item["seq"]
        if item["duration_ms"] is not None and type(item["duration_ms"]) is not int:
            raise ValueError
        at = datetime.fromisoformat(str(item["occurred_at"]))
        if at.tzinfo is None or abs(time() - at.timestamp()) > RETENTION:
            raise ValueError
        item["occurred_at"] = at.astimezone(UTC)
        _validate(item)
    if decision is not None:
        if kind != "events" or items[-1]["stage"] != "request_finished":
            raise ValueError
        if set(decision) != {
            "attempt",
            "root",
            "session",
            "revision",
            "epoch",
            "turn_count",
            "question",
            "state",
            "mode",
            "citations",
        }:
            raise ValueError
        for name in ("attempt", "root", "session"):
            decision[name] = UUID(str(decision[name]))
        if (
            decision["attempt"] != first["attempt_id"]
            or decision["root"] != items[-1]["root_trace_id"]
            or decision["question"] != safe_version(decision["question"])
            or decision["citations"] != safe_refs(decision["citations"])
            or decision["mode"] not in (None, "GENERAL", "TEMPLATE", "EXPLAIN")
            or decision["state"]
            not in ("EXPIRED", "ACTIVE", "EARLY_STOPPED", "COMPLETED")
            or not all(type(decision[k]) is int for k in ("revision", "turn_count"))
            or (decision["epoch"] is not None and type(decision["epoch"]) is not int)
        ):
            raise ValueError
    return items, decision


class Journal:
    def __init__(self, path, telemetry):
        self.path = Path(path)
        self.log = telemetry
        if not self.path.is_absolute() or self.path.is_symlink():
            raise ValueError("Private trace location required")
        self.path.parent.mkdir(mode=0o700, exist_ok=True, parents=True)
        if not self.path.exists():
            try:
                os.close(
                    os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
                )
            except FileExistsError:
                pass
        with self.db() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS pending(
              key TEXT PRIMARY KEY, env TEXT NOT NULL, kind TEXT NOT NULL, body TEXT NOT NULL,
              created REAL NOT NULL, tries INTEGER DEFAULT 0, due REAL DEFAULT 0,
              lease TEXT, blocked INTEGER DEFAULT 0)""")
            db.execute("CREATE INDEX IF NOT EXISTS ready ON pending(env,blocked,due)")
        self.stop = Event()
        self.worker = None

    @contextmanager
    def db(self):
        with closing(sqlite3.connect(self.path, timeout=2, isolation_level=None)) as db:
            db.execute("PRAGMA synchronous=FULL")
            db.execute("PRAGMA secure_delete=ON")
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.commit()

    def enqueue(self, kind, items, decision=None):
        items, decision = checked(
            self.log.env,
            kind,
            [dict(x) for x in items],
            dict(decision) if decision is not None else None,
        )
        key = kind + "/" + str(items[-1]["event_id"])
        body = json.dumps([items, decision], default=str, separators=(",", ":"))
        if len(body) > 131072:
            raise Unavailable
        with self.db() as db:
            if db.execute("SELECT count(*) FROM pending").fetchone()[0] >= LIMIT:
                raise Unavailable
            db.execute(
                """INSERT INTO pending(key,env,kind,body,created) VALUES (?,?,?,?,?)
                          ON CONFLICT(key) DO NOTHING""",
                (key, self.log.env, kind, body, time()),
            )

    def drain(self, maximum=32):
        recovered = 0
        for _ in range(maximum):
            if self.stop.is_set():
                break
            token = uuid4().hex
            with self.db() as db:
                expired = db.execute(
                    "DELETE FROM pending WHERE created < ?", (time() - RETENTION,)
                ).rowcount
                if expired:
                    self.log.metrics.trace_failed()
                    self.log._log(
                        {"reason_code": "TRACE_JOURNAL_EXPIRED", "count": expired}
                    )
                row = db.execute(
                    """SELECT key,kind,body,tries FROM pending
                    WHERE env=? AND blocked=0 AND due<=? ORDER BY created LIMIT 1""",
                    (self.log.env, time()),
                ).fetchone()
                if not row:
                    break
                key, kind, body, tries = row
                db.execute(
                    "UPDATE pending SET lease=?, due=? WHERE key=?",
                    (token, time() + 30, key),
                )
            # No SQLite lock across a DB call. Re-delivery after lost ACK or
            # process exit uses the original event and attempt keys.
            try:
                events, decision = checked(self.log.env, kind, *json.loads(body))
                if key != kind + "/" + str(events[-1]["event_id"]):
                    raise ValueError
                if kind == "ingress":
                    self.log._insert_ingress(events[0])
                else:
                    self.log._insert_events(events, decision)
            except Exception as exc:  # noqa: BLE001 - isolate failed deliveries, redact driver details
                state = self.log._cause(exc)
                permanent = isinstance(
                    exc, (ValueError, KeyError, TypeError, IndexError)
                ) or state.startswith(("22", "23"))
                with self.db() as db:
                    db.execute(
                        """UPDATE pending SET tries=tries+1, due=?, blocked=?, lease=NULL
                                   WHERE key=? AND lease=?""",
                        (
                            time() + min(300, 2 ** min(tries + 1, 9)),
                            int(permanent),
                            key,
                            token,
                        ),
                    )
                self.log._log(
                    {
                        "reason_code": "TRACE_JOURNAL_BLOCKED"
                        if permanent
                        else "TRACE_JOURNAL_RETRY",
                        "db_state": state,
                    }
                )
                if not permanent:
                    break
            else:
                with self.db() as db:
                    recovered += db.execute(
                        "DELETE FROM pending WHERE key=? AND lease=?", (key, token)
                    ).rowcount
        if recovered:
            self.log._log(
                {"reason_code": "TRACE_JOURNAL_RECOVERED", "count": recovered}
            )
        return recovered

    def start(self):
        def sweep():
            while not self.stop.is_set():
                try:
                    self.drain()
                except (sqlite3.Error, OSError):
                    self.log.metrics.trace_failed()
                    self.log._log({"reason_code": "TRACE_JOURNAL_UNAVAILABLE"})
                self.stop.wait(3)

        self.worker = Thread(target=sweep, name="trace-recovery", daemon=True)
        self.worker.start()

    def close(self):
        self.stop.set()
        if self.worker:
            self.worker.join(5)
