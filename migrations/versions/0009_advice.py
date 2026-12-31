"""Pin EXPLAIN opt-in at Gate 1. Keep the one-shot ledger independent of content."""
from alembic import op

revision = "0009"
down_revision = "0008"
branch_labels = depends_on = None


def upgrade():
    op.execute("""
        ALTER TABLE app.preference ADD COLUMN explain_generation bigint NOT NULL DEFAULT 0;
        CREATE FUNCTION app.explain_generation() RETURNS trigger LANGUAGE plpgsql
        SET search_path=pg_catalog,pg_temp AS $$
        BEGIN
            NEW.explain_generation := OLD.explain_generation +
                (NEW.allow_explain IS DISTINCT FROM OLD.allow_explain)::int;
            RETURN NEW;
        END $$;
        CREATE TRIGGER explain_generation BEFORE UPDATE ON app.preference
            FOR EACH ROW EXECUTE FUNCTION app.explain_generation();
        ALTER TABLE app.assessment_manifest
            ADD COLUMN explain_model text,
            ADD COLUMN explain_generation bigint,
            ADD COLUMN selector text NOT NULL DEFAULT 'V2' CHECK(selector IN ('V2','V3')),
            ADD CHECK((explain_generation IS NULL)=(explain_model IS NULL));
        ALTER TABLE app.llm_reservation ADD COLUMN ticket_hash app.sha256;
        ALTER TABLE app.advice ADD COLUMN knowledge_epoch bigint, ADD COLUMN policy text;
    """)
    # A runtime login can neither reset a budget nor update a provider result directly.
    op.execute("""
        CREATE FUNCTION app.explain_step(actor uuid, aid uuid, sid uuid, rev integer,
            generation bigint, model text, expected_epoch bigint, ticket uuid, step text,
            usage_tokens integer, usage_cost numeric) RETURNS boolean
        LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $$
        DECLARE
            receipt text := encode(sha256(convert_to(ticket::text,'UTF8')),'hex');
        BEGIN
            IF ticket IS NULL OR actor IS NULL OR aid IS NULL THEN RETURN false; END IF;
            IF step IN ('RESERVED','SENT') THEN
                PERFORM 1 FROM app.principal p JOIN app.role_grant g ON g.principal_id=p.id
                    WHERE p.id=actor AND p.state='ACTIVE' AND g.role='USER' FOR SHARE OF p,g;
                IF NOT FOUND THEN RETURN false; END IF;
                PERFORM 1 FROM app.assessment a JOIN app.assessment_manifest m ON m.assessment_id=a.id
                    JOIN app.verification_session s ON s.assessment_id=a.id AND s.owner_id=a.owner_id
                    JOIN app.preference f ON f.principal_id=a.owner_id
                    JOIN app.live_knowledge k ON k.id=a.release_id AND k.content_hash=m.kb_hash
                    JOIN app.knowledge_control c ON c.epoch=expected_epoch
                    WHERE a.id=aid AND a.owner_id=actor AND a.route='VERIFY'
                      AND m.explain_model=model AND m.explain_generation=generation
                      AND f.allow_explain AND f.explain_generation=generation
                      AND s.id=sid AND s.state='COMPLETED' AND s.revision=rev
                      AND s.stop_reason IN ('ENOUGH_FACTS','TURN_LIMIT')
                      AND s.expires_at>clock_timestamp() AND k.published_at IS NOT NULL
                      AND k.question_version=m.versions->>'questions'
                      AND EXISTS (SELECT FROM app.evidence e WHERE e.assessment_id=a.id
                                  AND e.snapshot_id=a.snapshot_id)
                    FOR SHARE OF a,s,f,c;
                IF NOT FOUND THEN RETURN false; END IF;
            END IF;
            IF step='RESERVED' THEN
                INSERT INTO app.llm_reservation
                    (assessment_id,owner_hash,status,prompt_version,model_version,ticket_hash)
                VALUES (aid,encode(sha256(convert_to(actor::text||':'||aid::text,'UTF8')),'hex'),
                        'RESERVED','m9-1',model,receipt)
                ON CONFLICT (assessment_id) DO NOTHING RETURNING assessment_id INTO aid;
            ELSIF step IN ('SENT','CANCELLED') THEN
                UPDATE app.llm_reservation SET status=step,sent_count=(step='SENT')::int,
                    sent_at=CASE WHEN step='SENT' THEN clock_timestamp() END
                WHERE assessment_id=aid AND status='RESERVED' AND sent_count=0
                  AND ticket_hash=receipt AND model_version=model
                  AND owner_hash=encode(sha256(convert_to(actor::text||':'||aid::text,'UTF8')),'hex')
                RETURNING assessment_id INTO aid;
            ELSIF step IN ('SUCCESS','ERROR','TIMEOUT') THEN
                UPDATE app.llm_reservation SET status=step,tokens=usage_tokens,cost=usage_cost
                WHERE assessment_id=aid AND status='SENT' AND sent_count=1
                  AND ticket_hash=receipt AND model_version=model
                  AND owner_hash=encode(sha256(convert_to(actor::text||':'||aid::text,'UTF8')),'hex')
                RETURNING assessment_id INTO aid;
            ELSE
                RETURN false;
            END IF;
            RETURN FOUND;
        END $$;
        REVOKE ALL ON FUNCTION app.explain_step FROM PUBLIC;
    """)


def downgrade():
    raise RuntimeError("Restore a verified backup and reconcile spent EXPLAIN budgets first.")
