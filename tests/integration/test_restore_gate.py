"""M12 isolated preflight rehearsal. Never restore production data here."""

import os

import psycopg
import pytest
from psycopg.conninfo import conninfo_to_dict, make_conninfo

from scripts.verify_restore import compare
from tests.integration.test_database import cluster, disposable_database, pg_tool
from tests.integration.test_history import headers
from tests.integration.test_orchestrator import (
    ANALYZE,
    READ,
    case,
    identity,
    ok,
    request,
)


def test_block_stale_restore_after_owner_erasure(case, cluster):
    with case.client() as api:
        aid = ok(api.post(ANALYZE, json=request()))["assessment_id"]
    info = conninfo_to_dict(case.db.runtime_dsn)
    origin = make_conninfo(cluster, dbname=info["dbname"])
    case.db.runtime.close()
    case.db.owner.close()
    tools = os.getenv("PG_TEST_BIN") or os.getenv("PG_TEST_CONTAINER")
    with disposable_database(cluster, template=None if tools else info["dbname"]) as restored:
        if tools:
            dump = pg_tool(origin, "pg_dump", ["--format=custom", "--no-acl"])
            pg_tool(restored, "pg_restore", ["--no-owner", "--exit-on-error"], dump)
        with pytest.raises(ValueError, match="distinct"):
            compare(origin, origin)
        assert compare(origin, restored)["result"] == "MATCH"
        with psycopg.connect(restored) as conn:
            conn.execute("INSERT INTO app.collection_digest(content_hash) VALUES (repeat('9',64))")
        assert compare(origin, restored)["mismatches"] == ["collected"]
        with psycopg.connect(restored) as conn:
            conn.execute("DELETE FROM app.collection_digest WHERE content_hash=repeat('9',64)")
        with psycopg.connect(restored) as conn:
            conn.execute("UPDATE app.idempotency SET status='PENDING' WHERE resource_id=%s", (aid,))
        pending = compare(origin, restored)
        assert "pending_commands" in pending["blockers"] and "replays" in pending["mismatches"]
        with psycopg.connect(restored) as conn:
            conn.execute("UPDATE app.idempotency SET status='COMPLETE' WHERE resource_id=%s", (aid,))
            conn.execute("UPDATE app.principal SET revision=revision+1 WHERE id=%s", (case.owner,))
        assert compare(origin, restored)["mismatches"] == ["principals"]
        with case.client() as api:
            assert api.delete(READ + aid, headers=headers()).status_code == 204
        stale = compare(origin, restored)
        assert stale["result"] == "BLOCKED"
        assert {"tombstones", "live_assessments"} <= set(stale["mismatches"])
        with psycopg.connect(restored) as conn:
            assert conn.execute("SELECT 1 FROM app.assessment WHERE id=%s", (aid,)).fetchone()
