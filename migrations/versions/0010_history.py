"""Owner history, bounded erasure and anonymized feedback. Preserve the send ledger."""
from alembic import op

revision = "0010"
down_revision = "0009"
branch_labels = depends_on = None


def upgrade():
    op.execute("""
        ALTER TABLE app.assessment_manifest ADD COLUMN invite_verify boolean NOT NULL DEFAULT true;
        CREATE INDEX history_order ON app.assessment(owner_id,created_at DESC,id DESC);
        CREATE INDEX history_ttl ON app.assessment(created_at,id);
        CREATE INDEX snapshot_users ON app.assessment(snapshot_id);
        CREATE INDEX feedback_subject ON app.feedback(assessment_id,kind,target);
        CREATE INDEX history_jobs ON app.deletion_job(created_at,id)
            WHERE state IN ('QUEUED','RUNNING');
        -- Freeze visible IDs at confirmation. An in-flight write can have an old now().
        CREATE TABLE app.deletion_target (
            job_id uuid REFERENCES app.deletion_job ON DELETE CASCADE,
            assessment_id uuid NOT NULL, PRIMARY KEY(job_id,assessment_id)
        );
        CREATE TABLE app.history_tombstone (
            assessment_id uuid PRIMARY KEY, owner_id uuid NOT NULL,
            session_id uuid UNIQUE, deleted_at timestamptz NOT NULL DEFAULT clock_timestamp()
        );
        CREATE TABLE app.object_purge (
            snapshot_id uuid PRIMARY KEY, assessment_id uuid UNIQUE NOT NULL,
            queued_at timestamptz NOT NULL DEFAULT clock_timestamp()
        );
        CREATE FUNCTION app.no_resurrection() RETURNS trigger
        LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $$
        BEGIN
            IF EXISTS (SELECT FROM app.history_tombstone WHERE assessment_id=NEW.id) THEN
                RAISE EXCEPTION 'retired assessment';
            END IF;
            RETURN NEW;
        END $$;
        CREATE TRIGGER no_resurrection BEFORE INSERT ON app.assessment
            FOR EACH ROW EXECUTE FUNCTION app.no_resurrection();
    """)
    op.execute("""
        CREATE FUNCTION app.erase_history(who uuid, aid uuid, cause text) RETURNS uuid
        LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $$
        DECLARE snap uuid; sid uuid; uri text; removed uuid;
        BEGIN
            SELECT snapshot_id INTO snap FROM app.assessment
                WHERE owner_id=who AND id=aid FOR UPDATE;
            IF NOT FOUND THEN RETURN NULL; END IF;
            SELECT id INTO sid FROM app.verification_session
                WHERE assessment_id=aid AND owner_id=who FOR UPDATE;
            SELECT object_uri INTO uri FROM app.snapshot WHERE id=snap AND owner_id=who FOR UPDATE;
            INSERT INTO app.history_tombstone(assessment_id,owner_id,session_id) VALUES (aid,who,sid);
            UPDATE app.idempotency SET status='DELETED',resource_id=NULL,proposal_id=NULL,
                lease_until=NULL,generation=NULL,
                expires_at=greatest(expires_at,clock_timestamp()+interval '90 days')
            WHERE owner_id=who AND status='COMPLETE' AND (
                resource_id IN (aid,sid) OR resource_id IN (
                    SELECT id FROM app.feedback WHERE assessment_id=aid));
            UPDATE app.feedback SET owner_id=NULL,assessment_id=NULL,
                target=CASE WHEN target IN ('ASSESSMENT','ADVICE') THEN target
                            WHEN left(target,9)='QUESTION:' THEN 'QUESTION' ELSE 'EVIDENCE' END
                WHERE assessment_id=aid;
            -- The M7 trigger emits PURGE even when parent rows disappear.
            DELETE FROM app.verification_session WHERE id=sid;
            DELETE FROM app.assessment WHERE id=aid AND owner_id=who;
            IF NOT EXISTS (SELECT FROM app.assessment WHERE snapshot_id=snap) THEN
                IF uri IS NOT NULL THEN
                    IF uri <> 'v1/' || replace(snap::text,'-','') THEN
                        RAISE EXCEPTION 'unexpected snapshot identity';
                    END IF;
                    INSERT INTO app.object_purge(snapshot_id,assessment_id) VALUES (snap,aid);
                    removed := snap;
                END IF;
                DELETE FROM app.snapshot WHERE id=snap AND owner_id=who;
            END IF;
            INSERT INTO app.audit_event(actor_id,action,resource,reason)
                VALUES (who,'DELETE_ASSESSMENT',aid::text,cause);
            RETURN removed;
        END $$;
        CREATE FUNCTION app.erase_one(who uuid, aid uuid) RETURNS uuid
        LANGUAGE sql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $$
            SELECT app.erase_history(who,aid,'OWNER')
        $$;
        REVOKE ALL ON FUNCTION app.erase_history,app.erase_one FROM PUBLIC;
    """)
    op.execute("""
        CREATE FUNCTION app.erase_next() RETURNS boolean
        LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $$
        DECLARE jid uuid; aid uuid; who uuid; cutoff timestamptz;
        BEGIN
            SELECT j.id,j.owner_id,j.cutoff_at,t.assessment_id INTO jid,who,cutoff,aid
              FROM app.deletion_job j JOIN app.deletion_target t ON t.job_id=j.id
             WHERE j.state IN ('QUEUED','RUNNING')
               AND NOT EXISTS (SELECT FROM app.object_purge WHERE assessment_id=t.assessment_id)
             ORDER BY j.created_at,j.id,t.assessment_id LIMIT 1 FOR UPDATE OF j SKIP LOCKED;
            IF FOUND THEN
                IF EXISTS (SELECT FROM app.assessment WHERE id=aid AND owner_id=who
                           AND created_at<=cutoff) THEN
                    PERFORM app.erase_history(who,aid,'HISTORY');
                END IF;
                IF NOT EXISTS (SELECT FROM app.object_purge WHERE assessment_id=aid) THEN
                    DELETE FROM app.deletion_target WHERE job_id=jid AND assessment_id=aid;
                END IF;
                UPDATE app.deletion_job SET
                    pending_count=(SELECT count(*) FROM app.deletion_target WHERE job_id=jid),
                    state='RUNNING' WHERE id=jid;
                UPDATE app.deletion_job SET state='COMPLETE',finished_at=clock_timestamp()
                    WHERE id=jid AND pending_count=0;
                RETURN true;
            END IF;
            SELECT id,owner_id INTO aid,who FROM app.assessment
                WHERE created_at<=clock_timestamp()-interval '30 days'
                ORDER BY created_at,id LIMIT 1 FOR UPDATE SKIP LOCKED;
            IF NOT FOUND THEN RETURN false; END IF;
            PERFORM app.erase_history(who,aid,'TTL');
            RETURN true;
        END $$;
        CREATE FUNCTION app.claim_purge(snap uuid, ignore_ids uuid[]) RETURNS uuid
        LANGUAGE sql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $$
            DELETE FROM app.object_purge WHERE snapshot_id=(
                SELECT snapshot_id FROM app.object_purge WHERE (snap IS NULL OR snapshot_id=snap)
                AND snapshot_id<>ALL(ignore_ids)
                ORDER BY queued_at,snapshot_id LIMIT 1 FOR UPDATE SKIP LOCKED
            ) RETURNING snapshot_id
        $$;
        REVOKE ALL ON FUNCTION app.erase_next,app.claim_purge FROM PUBLIC;
    """)


def downgrade():
    raise RuntimeError("Restore from a verified backup and reconcile erasures before serving.")
