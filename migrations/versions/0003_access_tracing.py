"""Request safety, audit correlation and recoverable idempotency leases."""
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = depends_on = None


def upgrade():
    op.execute("""
        ALTER TABLE app.trace_event
            ADD event_id uuid UNIQUE,
            ADD attempt_id uuid,
            ADD seq int,
            ADD root_trace_id uuid,
            ADD span_id varchar(16),
            ADD parent_span_id varchar(16),
            ADD status text,
            ADD schema_version int,
            ADD occurred_at timestamptz,
            ADD ingested_at timestamptz DEFAULT clock_timestamp(),
            ADD env text,
            ADD UNIQUE(attempt_id, seq)
    """)
    op.execute("CREATE INDEX trace_root ON app.trace_event(root_trace_id, occurred_at)")
    op.execute("ALTER TABLE app.audit_event ADD trace_id uuid, ADD result text")
    op.execute("ALTER TABLE app.idempotency ADD lease_until timestamptz, ADD generation uuid")
    op.execute("""
        CREATE TABLE app.request_quota (
            principal_id uuid PRIMARY KEY REFERENCES app.principal,
            window_start timestamptz NOT NULL,
            used integer NOT NULL CHECK (used > 0)
        )
    """)
    # Runtime has no direct UPDATE on principal or write access to role_grant.
    # Lock both principals in stable order before checking the actor's live grants.
    op.execute("""
        CREATE FUNCTION app.change_principal(
            actor uuid, target uuid, expected int, reason_code text, request_trace uuid,
            new_state text, new_roles text[]
        ) RETURNS int LANGUAGE plpgsql SECURITY DEFINER
        SET search_path = pg_catalog, pg_temp AS $$
        DECLARE
            current_rev int;
            old_value text;
            new_value text;
        BEGIN
            IF actor = target OR target IS NULL THEN RETURN -403; END IF;
            PERFORM 1 FROM app.principal WHERE id IN (actor, target) ORDER BY id FOR UPDATE;
            IF NOT EXISTS (
                SELECT FROM app.principal p JOIN app.role_grant g ON g.principal_id = p.id
                 WHERE p.id = actor AND p.state = 'ACTIVE' AND g.role = 'RELEASER'
            ) THEN RETURN -403; END IF;
            SELECT revision, state INTO current_rev, old_value FROM app.principal WHERE id = target;
            IF NOT FOUND THEN RETURN -404; END IF;
            IF expected IS DISTINCT FROM current_rev THEN RETURN -409; END IF;
            IF (new_roles IS NULL) = (new_state IS NULL) OR request_trace IS NULL
                OR reason_code IS NULL OR reason_code NOT IN
                    ('TEAM_CHANGE','REVIEWED','ACCESS_REVOKED','SECURITY_REVIEW','ACCOUNT_RECOVERY')
                OR (new_state IS NOT NULL AND new_state NOT IN ('ACTIVE','DISABLED'))
                OR cardinality(new_roles) <> (SELECT count(DISTINCT role) FROM unnest(new_roles) role)
                OR EXISTS (SELECT FROM unnest(new_roles) r WHERE r IS NULL OR r NOT IN
                    ('USER','SUPPORT','KB_EDITOR','KB_REVIEWER','RELEASER','ML_ENGINEER','AUDITOR'))
                THEN RETURN -422; END IF;
            IF new_roles IS NOT NULL THEN
                SELECT string_agg(role, ',' ORDER BY role) INTO old_value
                    FROM app.role_grant WHERE principal_id = target;
                DELETE FROM app.role_grant WHERE principal_id = target;
                INSERT INTO app.role_grant(principal_id, role)
                    SELECT DISTINCT target, r FROM unnest(new_roles) r;
                SELECT string_agg(role, ',' ORDER BY role) INTO new_value
                    FROM app.role_grant WHERE principal_id = target;
            ELSE
                new_value := new_state;
            END IF;
            UPDATE app.principal SET state = coalesce(new_state, state), revision = revision + 1
                WHERE id = target;
            INSERT INTO app.audit_event
                (actor_id, action, resource, reason, before_version, after_version, trace_id, result)
            VALUES (actor, CASE WHEN new_roles IS NULL THEN 'PRINCIPAL_STATE' ELSE 'PRINCIPAL_ROLES' END,
                    target::text, reason_code, concat(current_rev, '/', old_value),
                    concat(current_rev + 1, '/', new_value), request_trace, 'COMMITTED');
            RETURN current_rev + 1;
        END $$
    """)
    op.execute("""
        REVOKE ALL ON FUNCTION app.change_principal(uuid,uuid,int,text,uuid,text,text[]) FROM PUBLIC
    """)


def downgrade():
    raise RuntimeError("Restore a verified backup to preserve lease, trace and audit records.")
