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
        _check_role(connection, role)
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
        if connection.execute("SELECT to_regclass('app.context_mapping')").fetchone()[0]:
            if connection.execute("SELECT has_table_privilege(%s,'app.context_watermark','UPDATE')",
                                  (role,)).fetchone()[0]:
                raise ValueError("Use different API and cleanup roles")
            grants += (
                "INSERT, UPDATE (shown,pending_question_id,pending_turn_id,turn_count,p2_shadow,stop_reason) "
                "ON app.verification_session",
                "SELECT, INSERT ON app.answer_revision",
                "SELECT ON app.context_mapping",
                "SELECT, INSERT, UPDATE (invite_verify,allow_explain,remember_presentation,"
                "contribute_context,concise,revision) ON app.preference",
                "SELECT (assessment_id), DELETE ON app.advice",
            )
        if connection.execute("SELECT to_regclass('app.knowledge_control')").fetchone()[0]:
            # A --no-acl logical restore recreates function defaults. Reapply
            # the private boundary before admitting the API or cleanup roles.
            connection.execute("""
                REVOKE ALL ON FUNCTION app.check_package, app.publish_package,
                    app.manage_knowledge, app.switch_model, app.change_principal FROM PUBLIC
            """)
            grants += (
                "SELECT ON app.source,app.knowledge_document,app.knowledge_control,"
                "app.knowledge_pointer,app.live_item,app.live_knowledge,app.context_card",
                "UPDATE (singleton) ON app.knowledge_control",
                "EXECUTE ON FUNCTION app.manage_knowledge",
            )
        if connection.execute("SELECT to_regprocedure('app.explain_generation()')").fetchone()[0]:
            connection.execute("REVOKE ALL ON FUNCTION app.explain_step FROM PUBLIC")
            grants += (
                "SELECT, INSERT ON app.advice",
                "EXECUTE ON FUNCTION app.explain_step",
            )
        if connection.execute("SELECT to_regclass('app.history_tombstone')").fetchone()[0]:
            _protect_history(connection)
            grants += (
                "SELECT ON app.history_tombstone",
                "SELECT, INSERT ON app.feedback, app.deletion_job",
                "INSERT ON app.deletion_target",
                "EXECUTE ON FUNCTION app.erase_one,app.claim_purge",
            )
        for grant in grants:
            connection.execute(
                sql.SQL("GRANT {} TO {}").format(sql.SQL(grant), sql.Identifier(role))
            )

        if connection.execute("SELECT to_regclass('app.context_watermark')").fetchone()[0]:
            connection.execute(sql.SQL("REVOKE DELETE ON app.context_outbox FROM {}").format(
                sql.Identifier(role)))


def grant_cleanup(connection: psycopg.Connection, role: str) -> None:
    """A separate worker can expire and acknowledge, never read answers or modify P1."""
    grants = (
        "USAGE ON SCHEMA app",
        "SELECT (id,state,revision,expires_at), UPDATE (state,revision) ON app.verification_session",
        "SELECT (session_id,expires_at), DELETE ON app.context_proposal",
        "SELECT (session_id), DELETE ON app.context_receipt, app.context_event",
        "SELECT, INSERT, UPDATE (delivered_at,attempts,available_at) ON app.context_outbox",
        "SELECT, INSERT, UPDATE ON app.context_watermark",
        "INSERT ON app.audit_event",
        "USAGE ON SEQUENCE app.audit_event_id_seq",
    )
    with connection.transaction():
        _check_role(connection, role)
        if connection.execute("SELECT has_table_privilege(%s,'app.principal','SELECT')",
                              (role,)).fetchone()[0]:
            raise ValueError("Use different API and cleanup roles")
        if connection.execute("SELECT to_regclass('app.history_tombstone')").fetchone()[0]:
            _protect_history(connection)
            grants += ("EXECUTE ON FUNCTION app.erase_next,app.claim_purge",)
        for grant in grants:
            connection.execute(sql.SQL("GRANT {} TO {}").format(sql.SQL(grant), sql.Identifier(role)))


def _protect_history(connection):
    # Restoring with --no-acl resets function execution privileges.
    connection.execute("""
        REVOKE ALL ON FUNCTION app.erase_history,app.erase_one,app.erase_next,app.claim_purge FROM PUBLIC
    """)


def _check_role(connection, role):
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
