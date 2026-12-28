"""Explicit runtime privileges. Run as the migration owner after upgrading."""

import psycopg
from psycopg import sql

# No DDL, no access to research, no editing roles, models, committed P1 or the LLM ledger.
# UPDATE on a guarded key allows FOR SHARE without exposing mutable columns.
GRANTS = (
    "USAGE ON SCHEMA app",
    "SELECT ON app.principal, app.role_grant, app.assessment, app.model_bundle, "
    "app.deployment, app.question, app.knowledge_release, app.knowledge_item, app.context_code, "
    "app.llm_reservation, app.verification_session",
    "UPDATE (id) ON app.principal, app.assessment, app.knowledge_release, app.knowledge_item",
    "UPDATE (principal_id) ON app.role_grant",
    "UPDATE (release_id) ON app.context_code",
    "UPDATE (state, revision) ON app.verification_session",
    "SELECT, INSERT, UPDATE ON app.idempotency",
    "INSERT ON app.trace_event, app.audit_event, app.context_trace",
    "USAGE ON SEQUENCE app.trace_event_id_seq, app.audit_event_id_seq",
    "SELECT, INSERT, DELETE ON app.context_proposal, app.context_event, "
    "app.context_receipt, app.context_outbox",
    "UPDATE (proposal_id) ON app.context_proposal",
    "SELECT, INSERT, UPDATE (event_id) ON app.context_head",
)


def grant_runtime(connection: psycopg.Connection, role: str) -> None:
    """Grant a dedicated, pre-created role the minimum runtime permissions for the applied schema."""
    with connection.transaction():
        eligible = connection.execute(
            """
            SELECT 1 FROM pg_catalog.pg_roles AS r
            WHERE rolname = %s AND rolname <> current_user
              AND NOT (rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls)
              AND NOT EXISTS (SELECT 1 FROM pg_catalog.pg_auth_members WHERE member = r.oid)
              AND NOT has_schema_privilege(r.oid, 'app', 'CREATE')
              AND NOT has_schema_privilege(r.oid, 'research', 'USAGE')
              AND NOT has_schema_privilege(r.oid, 'public', 'CREATE')
              AND NOT EXISTS (
                SELECT 1 FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n
                  ON c.relnamespace=n.oid
                WHERE n.nspname IN ('app', 'research') AND c.relowner=r.oid
              )
            """,
            (role,),
        ).fetchone()
        if not eligible:
            raise ValueError("Expected an existing dedicated, unprivileged runtime role")
        grants = GRANTS
        if connection.execute("SELECT to_regclass('app.request_quota')").fetchone()[0]:
            grants += (
                "SELECT, INSERT, UPDATE ON app.request_quota",
                "SELECT ON app.trace_event",
                "EXECUTE ON FUNCTION app.change_principal(uuid,uuid,int,text,uuid,text,text[])",
            )
        if connection.execute("SELECT to_regclass('app.assessment_manifest')").fetchone()[0]:
            grants += (
                "SELECT, INSERT ON app.snapshot, app.assessment_manifest, app.predicted_label, "
                "app.evidence, app.label_evidence",
                "INSERT ON app.assessment",
                "UPDATE (scope) ON app.deployment",
                "UPDATE (id) ON app.model_bundle, app.question, app.snapshot",
            )
        if connection.execute("SELECT to_regclass('app.model_change')").fetchone()[0]:
            grants += (
                "EXECUTE ON FUNCTION app.switch_model",
                "SELECT (actor_id, key_hash, payload_hash, revision) ON app.model_change",
            )
        for grant in grants:
            connection.execute(
                sql.SQL("GRANT {} TO {}").format(sql.SQL(grant), sql.Identifier(role))
            )
