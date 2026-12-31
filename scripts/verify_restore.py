"""Compare a frozen reference with an isolated restore. Read-only, no row-level output."""

import json
import os
from itertools import zip_longest

import psycopg

# Compare the complete ordered sets. Counts alone cannot detect substituted rows.
# No user text, object bytes, token, URL, prompt, API credentials or export payload.
CHECKS = {
    "schema": "SELECT version_num FROM public.alembic_version ORDER BY 1",
    "tombstones": "SELECT assessment_id,owner_id,session_id,deleted_at FROM app.history_tombstone ORDER BY 1",
    "live_assessments": "SELECT id,owner_id,snapshot_id,trace_id,release_id FROM app.assessment ORDER BY 1",
    "sessions": "SELECT id,assessment_id,state,revision,expires_at FROM app.verification_session ORDER BY 1",
    "jobs": "SELECT id,owner_id,state,pending_count,cutoff_at FROM app.deletion_job ORDER BY 1",
    "budget": """SELECT assessment_id,owner_hash,status,sent_count,model_version,prompt_version
                 FROM app.llm_reservation ORDER BY 1""",
    "consent": """SELECT principal_id,revision,allow_explain,contribute_context,remember_presentation,
                  explain_generation,concise,invite_verify,contribution_since FROM app.preference ORDER BY 1""",
    "principals": "SELECT id,state,revision,privileges_changed_at FROM app.principal ORDER BY 1",
    "roles": "SELECT principal_id,role FROM app.role_grant ORDER BY 1,2",
    "tickets": """SELECT id,actor_id,actor_revision,actor_role,env,purpose,root_trace_id,subject_id,
                  expires_at,revoked_at FROM app.access_ticket ORDER BY 1""",
    "exports": """SELECT id,ticket_id,actor_id,digest,expires_at,downloaded_at,(payload<>'')
                  FROM app.ops_export ORDER BY 1""",
    "replays": """SELECT owner_id,operation,sha256(convert_to(key,'UTF8')),payload_hash,resource_id,status,
                  expires_at,generation,lease_until,proposal_id FROM app.idempotency ORDER BY 1,2,3""",
    "sources": """SELECT id,content_hash,expires_at,state,revision FROM app.source ORDER BY 1""",
    "items": """SELECT release_id,id,source_hash,expires_at,revoked_at FROM app.knowledge_item ORDER BY 1,2""",
    "cards": """SELECT id,signature,scope,positive_codes,guide_release,guide_id,state,support_count,
                    reviewer_id,author_id,expires_at FROM app.context_card ORDER BY 1""",
    "collection": """SELECT id,source_id,state,revision,source_revision,content_hash,enabled,
                     schedule,next_run_at,last_run_at,reason_code,failures,duplicates
                     FROM app.collection_job ORDER BY 1""",
    "attempts": """SELECT job_id,started_at,finished_at,outcome,content_hash FROM app.collection_attempt
                   ORDER BY 1,2,3,4,5""",
    "guide_numbers": "SELECT number,release_id,item FROM app.guide_number ORDER BY 1",
    "collected": "SELECT content_hash FROM app.collection_digest ORDER BY 1",
    "kb": "SELECT id,state,content_hash,question_version,valid_until FROM app.knowledge_release ORDER BY 1",
    "epoch": "SELECT epoch FROM app.knowledge_control ORDER BY 1",
    "deployment": "SELECT scope,bundle_id,release_id FROM app.deployment ORDER BY scope",
    "controls": "SELECT env,rag_enabled,explain_enabled FROM app.ops_control ORDER BY env",
}
BLOCKERS = {
    "unprocessed_deletions": """SELECT EXISTS(SELECT FROM app.deletion_target)
                            OR EXISTS(SELECT FROM app.deletion_job WHERE state<>'COMPLETE' OR pending_count<>0)""",
    "active_leases": "SELECT EXISTS(SELECT FROM app.collection_job WHERE lease_id IS NOT NULL)",
    "pending_objects": "SELECT EXISTS(SELECT FROM app.object_purge)",
    "resurrected": "SELECT EXISTS(SELECT FROM app.assessment a JOIN app.history_tombstone t ON t.assessment_id=a.id)",
    "pending_commands": "SELECT EXISTS(SELECT FROM app.idempotency WHERE status='PENDING')",
    "unresolved_sends": "SELECT EXISTS(SELECT FROM app.llm_reservation WHERE status IN ('RESERVED','SENT'))",
    "live_tickets": "SELECT EXISTS(SELECT FROM app.access_ticket WHERE revoked_at IS NULL AND expires_at>now())",
    "downloadable_exports": "SELECT EXISTS(SELECT FROM app.ops_export WHERE downloaded_at IS NULL AND expires_at>now())",
}


def compare(reference, restored):
    if not reference or not restored:
        raise ValueError("Both read-only connections are required")
    mismatches = []
    blockers = []
    with psycopg.connect(reference) as source, psycopg.connect(restored) as target:
        identities = []
        for conn in (source, target):
            conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            conn.execute("SET LOCAL statement_timeout = '60s'")
            identities.append(
                conn.execute(
                    "SELECT current_database(),inet_server_addr(),inet_server_port()"
                ).fetchone()
            )
            if conn.execute("SELECT version_num FROM public.alembic_version").fetchall() != [("0013",)]:
                raise ValueError("Unexpected revision")
        if identities[0] == identities[1]:
            raise ValueError("Use a distinct restore")
        for name, query in CHECKS.items():
            with source.cursor("ref_rows") as a, target.cursor("restored_rows") as b:
                a.execute(query)
                b.execute(query)
                if any(x != y for x, y in zip_longest(a, b)):
                    mismatches.append(name)
        for name, sql in BLOCKERS.items():
            if target.execute(sql).fetchone()[0]:
                blockers.append(name)
    return {
        "checks": len(CHECKS),
        "mismatches": mismatches,
        "blockers": blockers,
        "result": "BLOCKED" if mismatches or blockers else "MATCH",
    }


def main():
    try:
        report = compare(os.environ["REFERENCE_READONLY_URL"], os.environ["RESTORE_READONLY_URL"])
    except Exception:
        raise SystemExit("RESTORE_CHECK_UNAVAILABLE") from None
    print(json.dumps(report))
    if report["result"] != "MATCH":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
