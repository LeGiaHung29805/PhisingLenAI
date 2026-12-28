"""Gate 2 turns, release-specific mappings and a durable invalidation log."""
from alembic import op

revision = "0007"
down_revision = "0006"
branch_labels = depends_on = None


def upgrade():
    op.execute("""
        ALTER TABLE app.verification_session
            ADD shown text[] NOT NULL DEFAULT '{}', ADD pending_question_id text, ADD pending_turn_id uuid,
            ADD CHECK ((pending_question_id IS NULL) = (pending_turn_id IS NULL)),
            ADD FOREIGN KEY (release_id,pending_question_id) REFERENCES app.question(release_id,id);
        CREATE INDEX verification_expiry ON app.verification_session(expires_at)
            WHERE state <> 'EXPIRED';
        ALTER TABLE app.answer_revision ADD turn_id uuid;
        CREATE TRIGGER immutable_answer BEFORE UPDATE ON app.answer_revision
            FOR EACH ROW EXECUTE FUNCTION app.block_mutation();
        ALTER TABLE app.question ADD separate_event boolean NOT NULL DEFAULT false,
            ADD priority smallint NOT NULL DEFAULT 100;
        ALTER TABLE app.idempotency ADD proposal_id uuid;
        CREATE INDEX verification_receipts ON app.idempotency(resource_id)
            WHERE status='COMPLETE';

        -- A mapping is reviewed with its release. An ordinary code is never implicitly a YES.
        CREATE TABLE app.context_mapping (
            release_id text, topic text, object_key text CHECK (object_key IN ('A','B','C')),
            slot smallint, code text, context_code text NOT NULL,
            answer text NOT NULL CHECK (answer IN ('YES','NO','UNKNOWN')),
            separate_event boolean NOT NULL DEFAULT false,
            PRIMARY KEY (release_id,topic,object_key,slot,code),
            FOREIGN KEY (release_id,topic,code,slot)
                REFERENCES app.context_code(release_id,topic,code,slot),
            FOREIGN KEY (release_id,context_code)
                REFERENCES app.question(release_id,context_code)
        );

        -- The queue itself must survive a cascade. Only opaque identifiers are retained.
        ALTER TABLE app.context_outbox DROP CONSTRAINT context_outbox_session_id_fkey,
            ALTER COLUMN session_id SET NOT NULL,
            ADD attempts smallint NOT NULL DEFAULT 0 CHECK (attempts BETWEEN 0 AND 5),
            ADD available_at timestamptz NOT NULL DEFAULT clock_timestamp();
        CREATE UNIQUE INDEX one_purge ON app.context_outbox(session_id) WHERE kind='PURGE';
        CREATE INDEX pending_delivery ON app.context_outbox(kind DESC,available_at)
            WHERE delivered_at IS NULL AND attempts < 5;
        CREATE TABLE app.context_watermark (
            session_id uuid PRIMARY KEY, event_id uuid NOT NULL UNIQUE,
            revision integer NOT NULL, purged boolean NOT NULL
        );
    """)
    op.execute("""
        CREATE FUNCTION app.forget_verification() RETURNS trigger
        LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
        BEGIN
            IF TG_OP='DELETE' THEN
                INSERT INTO app.context_outbox(event_id,session_id,revision,kind)
                VALUES (gen_random_uuid(),OLD.id,OLD.revision+1,'PURGE')
                ON CONFLICT (session_id) WHERE kind='PURGE' DO NOTHING;
            ELSE
                NEW.pending_question_id := NULL;
                NEW.pending_turn_id := NULL;
                NEW.shown := '{}';
                NEW.turn_count := 0;
                NEW.p2_shadow := NULL;
                NEW.stop_reason := NULL;
                DELETE FROM app.answer_revision WHERE session_id=OLD.id;
            END IF;
            DELETE FROM app.advice WHERE assessment_id=OLD.assessment_id;
            UPDATE app.idempotency SET status='DELETED',resource_id=NULL,proposal_id=NULL,
                expires_at=greatest(expires_at,clock_timestamp()+interval '90 days')
                WHERE resource_id=OLD.id AND owner_id=OLD.owner_id AND status='COMPLETE'
                AND operation IN ('verify_start','verify_answer','context_propose');
            IF TG_OP='DELETE' THEN RETURN OLD; END IF;
            RETURN NEW;
        END $$;
        REVOKE ALL ON FUNCTION app.forget_verification() FROM PUBLIC;
        CREATE TRIGGER expire_verification BEFORE UPDATE OF state ON app.verification_session
            FOR EACH ROW WHEN (NEW.state='EXPIRED') EXECUTE FUNCTION app.forget_verification();
        CREATE TRIGGER purge_verification BEFORE DELETE ON app.verification_session
            FOR EACH ROW EXECUTE FUNCTION app.forget_verification();
    """)


def downgrade():
    raise RuntimeError("Restore a verified backup and replay outstanding purges before serving.")
