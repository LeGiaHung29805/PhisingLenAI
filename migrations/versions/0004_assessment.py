"""Attach immutable Gate 1 metadata without inventing versions for legacy rows."""
from alembic import op


revision = "0004"
down_revision = "0003"
branch_labels = depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE app.assessment_manifest (
            assessment_id uuid PRIMARY KEY REFERENCES app.assessment ON DELETE CASCADE,
            claim_generation uuid NOT NULL UNIQUE,
            versions jsonb NOT NULL CHECK (
                jsonb_typeof(versions) = 'object' AND
                versions ?& ARRAY['bundle','schema','extractor','calibration',
                                  'kb','questions','taxonomy','policy']
            ),
            artifact_hash app.sha256 NOT NULL,
            kb_hash app.sha256 NOT NULL,
            model_revision int NOT NULL CHECK (model_revision >= 0),
            kb_revision int NOT NULL CHECK (kb_revision >= 0),
            status text NOT NULL CHECK (status IN ('OK','DEGRADED')),
            level text NOT NULL CHECK (level IN ('LOW','MEDIUM','HIGH','CRITICAL')),
            rule_hits text[] NOT NULL,
            reasons text[] NOT NULL
        )
    """)
    # Old label records have no verified model version. Leave them nullable.
    op.execute("ALTER TABLE app.predicted_label ADD model text CHECK (length(model) BETWEEN 1 AND 64)")
    op.execute("""
        CREATE TABLE app.label_evidence (
            assessment_id uuid NOT NULL,
            label text NOT NULL,
            evidence_id text NOT NULL,
            ordinal integer NOT NULL CHECK (ordinal >= 0),
            PRIMARY KEY (assessment_id, label, evidence_id),
            UNIQUE (assessment_id, label, ordinal),
            FOREIGN KEY (assessment_id, label)
                REFERENCES app.predicted_label (assessment_id, label) ON DELETE CASCADE,
            FOREIGN KEY (assessment_id, evidence_id)
                REFERENCES app.evidence (assessment_id, id) ON DELETE CASCADE
        )
    """)
    # The cleanup role may detach an expired private object after physical
    # removal. No other snapshot mutation or retention extension is permitted.
    op.execute("""
        CREATE FUNCTION app.guard_snapshot() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            IF OLD.object_uri IS NOT NULL AND NEW.object_uri IS NULL
               AND OLD.expires_at <= clock_timestamp() THEN
                OLD.object_uri := NULL;
                IF NEW IS NOT DISTINCT FROM OLD THEN RETURN NEW; END IF;
            END IF;
            RAISE EXCEPTION 'immutable snapshot';
        END $$
    """)
    op.execute("""
        CREATE TRIGGER immutable_snapshot BEFORE UPDATE ON app.snapshot
        FOR EACH ROW EXECUTE FUNCTION app.guard_snapshot()
    """)
    for table in ("assessment_manifest", "evidence", "predicted_label", "label_evidence"):
        op.execute(f"""
            CREATE TRIGGER immutable_{table} BEFORE UPDATE ON app.{table}
            FOR EACH ROW EXECUTE FUNCTION app.block_mutation()
        """)
    # The manifest seals the set, not just its individual rows. A restricted
    # writer must not append a new explanation to an existing assessment.
    op.execute("""
        CREATE FUNCTION app.guard_p1_insert() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            IF EXISTS (SELECT 1 FROM app.assessment_manifest
                       WHERE assessment_id = NEW.assessment_id) THEN
                RAISE EXCEPTION 'committed assessment';
            END IF;
            RETURN NEW;
        END $$
    """)
    for table in ("evidence", "predicted_label", "label_evidence"):
        op.execute(f"""
            CREATE TRIGGER before_commit_only BEFORE INSERT ON app.{table}
            FOR EACH ROW EXECUTE FUNCTION app.guard_p1_insert()
        """)
    # SELECT FOR SHARE needs UPDATE on at least one column. Restrict it to
    # the immutable identity, including for deployments and pinned questions.
    for table, key in (("deployment", "scope"), ("model_bundle", "id"), ("question", "id")):
        op.execute(f"""
            CREATE TRIGGER immutable_lock_key BEFORE UPDATE OF {key} ON app.{table}
            FOR EACH ROW EXECUTE FUNCTION app.block_mutation()
        """)


def downgrade():
    raise RuntimeError("Restore a verified backup to retain committed assessment manifests.")
