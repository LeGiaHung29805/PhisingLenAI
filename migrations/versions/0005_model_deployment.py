"""CAS for pre-approved model pointers. No runtime writes to weights, metrics or approval state."""
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE app.model_change (
            actor_id uuid NOT NULL REFERENCES app.principal,
            key_hash app.sha256 NOT NULL, payload_hash app.sha256 NOT NULL,
            scope text NOT NULL CHECK(scope IN ('MODEL_B1','MODEL_B3')),
            revision integer NOT NULL CHECK(revision > 0),
            before_version text NOT NULL, after_version text NOT NULL,
            PRIMARY KEY(actor_id, key_hash), UNIQUE(scope, revision)
        )
    """)
    op.execute("""
        CREATE FUNCTION app.switch_model(
            actor uuid, idem text, payload text, operation text, reason_code text,
            request_trace uuid, expected text, target text, target_mode text, artifact text,
            feature text, extractor_hash text, calibration_hash text, uri text
        ) RETURNS int LANGUAGE plpgsql SECURITY DEFINER
        SET search_path = pg_catalog, pg_temp AS $$
        DECLARE
            destination text := 'MODEL_' || target_mode;
            prior app.model_change;
            pointer app.deployment;
            old_version text := 'NONE@0';
            new_version text := target || '@' || artifact;
            next_revision int;
        BEGIN
            PERFORM 1 FROM app.principal p JOIN app.role_grant g ON g.principal_id=p.id
             WHERE p.id=actor AND p.state='ACTIVE' AND g.role='RELEASER' FOR SHARE OF p,g;
            IF NOT FOUND THEN RETURN -403; END IF;
            IF target_mode IS NULL OR target_mode NOT IN ('B1','B3') OR request_trace IS NULL
                OR reason_code IS NULL OR reason_code NOT IN ('REVIEWED','RECOVERY','QUALITY','INCIDENT')
                OR operation IS NULL OR operation NOT IN ('MODEL_PROMOTE','MODEL_ROLLBACK')
                OR idem IS NULL OR payload IS NULL THEN RETURN -422; END IF;

            -- Serialize bootstrap, concurrent changes and cross-mode reuse of an actor's key.
            -- Pointer changes are rare. Inference never takes this table lock.
            LOCK TABLE app.model_change IN SHARE ROW EXCLUSIVE MODE;
            SELECT * INTO prior FROM app.model_change WHERE actor_id=actor AND key_hash=idem;
            IF FOUND THEN
                IF prior.payload_hash IS DISTINCT FROM payload THEN RETURN -409; END IF;
                RETURN prior.revision;
            END IF;
            SELECT * INTO pointer FROM app.deployment WHERE scope=destination FOR UPDATE;
            IF FOUND THEN
                SELECT id || '@' || artifact_hash || '@' || pointer.revision INTO old_version
                  FROM app.model_bundle WHERE id=pointer.bundle_id FOR SHARE;
            END IF;
            IF old_version IS DISTINCT FROM expected OR target=pointer.bundle_id
                THEN RETURN -409; END IF;
            PERFORM 1 FROM app.model_bundle b WHERE b.id=target AND b.mode=target_mode
               AND b.state='APPROVED' AND b.artifact_hash=artifact AND b.feature_schema=feature
               AND b.extractor=extractor_hash AND b.calibration=calibration_hash
               AND b.artifact_uri=uri FOR SHARE;
            IF NOT FOUND THEN RETURN -409; END IF;
            IF operation='MODEL_ROLLBACK' AND NOT EXISTS (
                SELECT FROM app.model_change WHERE scope=destination
                    AND split_part(before_version,'@',1) || '@' || split_part(before_version,'@',2)=new_version
            ) THEN RETURN -409; END IF;
            next_revision := coalesce(pointer.revision, 0) + 1;
            INSERT INTO app.deployment(scope,bundle_id,revision)
              VALUES (destination,target,next_revision)
              ON CONFLICT(scope) DO UPDATE SET bundle_id=excluded.bundle_id, revision=excluded.revision;
            new_version := new_version || '@' || next_revision;
            INSERT INTO app.model_change VALUES
                (actor,idem,payload,destination,next_revision,old_version,new_version);
            INSERT INTO app.audit_event
                (actor_id, action, resource, reason, before_version, after_version, trace_id, result)
            VALUES (actor,operation,destination,reason_code,old_version,new_version,request_trace,'COMMITTED');
            RETURN next_revision;
        END $$
    """)
    op.execute("REVOKE ALL ON FUNCTION app.switch_model FROM PUBLIC")


def downgrade():
    raise RuntimeError("Restore a verified backup to preserve model changes and audit records.")
