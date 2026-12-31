"""One bounded pass over approved editorial sources. No arbitrary URL input from clients."""

import argparse
import json
import os
import re
import subprocess
import sys
from typing import Literal
from uuid import UUID, uuid4

import psycopg
from pydantic import Field
from sqlalchemy import text

from ..api.errors import Failure
from ..observability.service import _ENVS
from .contracts import Command, Reason


class NewJob(Command):
    source_id: UUID
    schedule: Literal["HOURLY", "DAILY", "WEEKLY"] | None
    reason: Reason


class StopJob(Command):
    expected_revision: int = Field(strict=True, ge=0, le=2**31 - 1)
    reason: Reason


def jobs(conn, cursor, limit):
    rows = (
        conn.execute(
            text("""
        SELECT * FROM app.job_console WHERE id>:cursor ORDER BY id LIMIT :count
    """),
            dict(cursor=cursor or UUID(int=0), count=limit + 1),
        )
        .mappings()
        .all()
    )
    return {
        "items": [dict(r) for r in rows[:limit]],
        "next_cursor": str(rows[limit - 1]["id"]) if len(rows) > limit else None,
    }


def command(conn, actor, body, job=None):
    jid = job or uuid4()
    params = dict(actor=actor.id, jid=jid, sid=None, schedule=None, rev=None)
    if isinstance(body, NewJob):
        params.update(sid=body.source_id, schedule=body.schedule)
    else:
        params.update(rev=body.expected_revision)
    status = conn.scalar(text("SELECT app.job_command(:actor,:jid,:sid,:schedule,:rev)"), params)
    if status != 200:
        raise Failure(status)
    row = dict(
        conn.execute(text("SELECT * FROM app.job_console WHERE id=:id"), {"id": jid}).mappings().one()
    )
    return row, str(params["rev"]) if job else None, str(row["revision"])


def fetch_digest(uri):
    # Bound the resolver, TLS and body together. No keys, cookies, DSNs or proxy settings.
    env = {k: os.environ[k] for k in ("SYSTEMROOT", "WINDIR") if k in os.environ}
    try:
        result = subprocess.run(
            [sys.executable, "-I", os.path.join(os.path.dirname(__file__), "fetch_digest.py")],
            env=env,
            input=uri.encode("utf8"),
            timeout=12,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except (OSError, subprocess.TimeoutExpired):
        return None, "TRANSIENT"
    if result.returncode or not re.fullmatch(
        rb"[a-f0-9]{64}|POLICY|BAD_CONTENT|TRANSIENT", result.stdout
    ):
        return None, "TRANSIENT"
    value = result.stdout.decode("ascii")
    return (value, None) if len(value) == 64 else (None, value)


def work(conn, env, allow, fetch=fetch_digest):
    if not conn.autocommit or conn.info.transaction_status != psycopg.pq.TransactionStatus.IDLE:
        raise ValueError("Claims must commit before I/O")
    claim = conn.execute("SELECT app.take_collection(%s)", (env,)).fetchone()[0]
    if not claim:
        return None
    if "error" in claim:
        return claim["error"]
    uri = claim["uri"]
    digest, problem = fetch(uri) if uri in allow else (None, "POLICY")
    return conn.execute(
        "SELECT app.finish_collection(%s,%s,%s,%s)", (env, claim["lease"], digest, problem)
    ).fetchone()[0]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["jobs", "cards"])
    parser.add_argument("--env", required=True, choices=sorted(_ENVS))
    parser.add_argument("--batch", type=int, default=10)
    args = parser.parse_args()
    if not 1 <= args.batch <= 100:
        parser.error("batch must be between 1 and 100")
    try:
        allow = json.loads(os.environ.get("COLLECTION_ALLOWLIST_JSON", "[]"))
        if not isinstance(allow, list) or not all(isinstance(uri, str) for uri in allow):
            raise ValueError
        with psycopg.connect(
            os.environ["COLLECTION_DATABASE_URL"],
            autocommit=True,
            connect_timeout=5,
            options="-c lock_timeout=2000 -c statement_timeout=30000",
        ) as conn:
            if args.mode == "cards":
                print(
                    json.dumps(
                        {
                            "created": conn.execute(
                                "SELECT app.propose_cards(%s)", (args.env,)
                            ).fetchone()[0]
                        }
                    )
                )
                return
            for _ in range(args.batch):
                status = work(conn, args.env, allow)
                if status is None:
                    break
                print(json.dumps({"outcome": status}))
    except (psycopg.Error, KeyError, ValueError):
        raise SystemExit("Collection configuration or transaction failed") from None


if __name__ == "__main__":
    main()
