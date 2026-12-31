"""Opt-in cohorts, fenced editorial collection and private worker capability."""

from alembic import op

revision = "0012"
down_revision = "0011"
branch_labels = depends_on = None


def upgrade():
    op.execute("""
    -- No retrospective consent. Even existing opt-ins start at migration time.
    ALTER TABLE app.preference ADD COLUMN contribution_since timestamptz;
    UPDATE app.preference SET contribution_since=clock_timestamp() WHERE contribute_context;
    CREATE FUNCTION app.consent_since() RETURNS trigger LANGUAGE plpgsql
      SET search_path=pg_catalog,pg_temp AS $$
    BEGIN
        IF NOT NEW.contribute_context THEN NEW.contribution_since:=NULL;
        ELSIF TG_OP='INSERT' OR NOT OLD.contribute_context THEN
            NEW.contribution_since:=clock_timestamp();
        ELSE NEW.contribution_since:=OLD.contribution_since;
        END IF;
        RETURN NEW;
    END $$;
    CREATE TRIGGER contribution_consent BEFORE INSERT OR UPDATE OF contribute_context
      ON app.preference FOR EACH ROW EXECUTE FUNCTION app.consent_since();

    CREATE FUNCTION app.card_hash(scope text,codes text[],release_key text,item text)
    RETURNS text LANGUAGE sql IMMUTABLE STRICT SET search_path=pg_catalog,pg_temp AS $$
        SELECT encode(sha256(convert_to('['||to_json(scope)::text||','||
            array_to_json(codes)::text||','||to_json(release_key)::text||','||
            to_json(item)::text||']','UTF8')),'hex')
    $$;
    -- The API never receives contributors or per-group counts. Only completed
    -- verifications created under the current grant may support an unpublished card.
    CREATE INDEX eligible_sessions ON app.verification_session(release_id,expires_at)
        WHERE state='COMPLETED';
    CREATE VIEW app.card_cohort AS
    WITH eligible AS MATERIALIZED (
        SELECT s.id,s.owner_id,s.release_id,s.assessment_id FROM app.verification_session s
        JOIN app.preference p ON p.principal_id=s.owner_id
        JOIN app.principal u ON u.id=s.owner_id AND u.state='ACTIVE'
        JOIN app.assessment a ON a.id=s.assessment_id AND a.owner_id=s.owner_id
        JOIN app.knowledge_pointer kp ON kp.release_id=s.release_id
        WHERE s.state='COMPLETED' AND s.expires_at>clock_timestamp()
          AND p.contribute_context AND a.created_at>=p.contribution_since
          AND EXISTS (SELECT FROM app.role_grant rg WHERE rg.principal_id=u.id AND rg.role='USER')
          AND NOT EXISTS(SELECT FROM app.deletion_target dt WHERE dt.assessment_id=a.id)
    ), changes AS (
        SELECT s.id,ar.revision,q.context_code,ar.answer
        FROM eligible s JOIN app.answer_revision ar ON ar.session_id=s.id
        JOIN app.question q ON (q.release_id,q.id)=(ar.release_id,ar.question_id)
        UNION ALL
        SELECT s.id,e.revision,m.context_code,m.answer FROM eligible s
        JOIN app.context_event e ON e.session_id=s.id
        JOIN app.context_mapping m ON (m.release_id,m.topic,m.object_key,m.slot,m.code)=
            (e.release_id,e.topic,e.object_key,e.slot,e.code)
        UNION ALL
        -- Tombstone the old code when an edit changes slots or retracts the value.
        SELECT s.id,e.revision,old.context_code,NULL FROM eligible s
        JOIN app.context_event e ON e.session_id=s.id
        JOIN app.context_event prev ON prev.event_id=e.previous_id
        JOIN app.context_mapping old ON (old.release_id,old.topic,old.object_key,old.slot,old.code)=
            (prev.release_id,prev.topic,prev.object_key,prev.slot,prev.code)
        LEFT JOIN app.context_mapping m ON (m.release_id,m.topic,m.object_key,m.slot,m.code)=
            (e.release_id,e.topic,e.object_key,e.slot,e.code)
        WHERE old.context_code IS DISTINCT FROM m.context_code
    ), latest AS (
        SELECT DISTINCT ON (id,context_code) id,context_code,answer FROM changes
        ORDER BY id,context_code,revision DESC
    ), facts AS (
        SELECT id,array_agg(context_code ORDER BY context_code) AS codes
        FROM latest WHERE answer='YES' GROUP BY id
    ), scopes AS (
        SELECT s.id,string_agg(DISTINCT l.label,'.' ORDER BY l.label) AS scope
        FROM eligible s JOIN app.predicted_label l ON l.assessment_id=s.assessment_id
        JOIN app.label_evidence e ON (e.assessment_id,e.label)=(l.assessment_id,l.label)
        WHERE l.value='YES' GROUP BY s.id
    )
    SELECT s.release_id,sc.scope,f.codes,count(DISTINCT s.owner_id)::int AS supporters
    FROM eligible s JOIN facts f USING(id) JOIN scopes sc USING(id)
    GROUP BY s.release_id,sc.scope,f.codes HAVING count(DISTINCT s.owner_id)>=5;

    CREATE TABLE app.guide_number (
        number bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        release_id text NOT NULL,item text NOT NULL, UNIQUE(release_id,item),
        FOREIGN KEY(release_id,item) REFERENCES app.knowledge_item(release_id,id)
    );
    INSERT INTO app.guide_number(release_id,item) SELECT release_id,id FROM app.knowledge_item;
    CREATE FUNCTION app.number_guide() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER
        SET search_path=pg_catalog,pg_temp AS $$
    BEGIN
        INSERT INTO app.guide_number(release_id,item) VALUES(NEW.release_id,NEW.id);
        RETURN NEW;
    END $$;
    CREATE TRIGGER number_item AFTER INSERT ON app.knowledge_item FOR EACH ROW
        EXECUTE FUNCTION app.number_guide();

    -- A guide must cover every positive code through the reviewed mappings.
    CREATE VIEW app.card_candidate AS
    SELECT c.*,i.id AS guide_id,r.author_id,l.valid_until,
           app.card_hash(c.scope,c.codes,c.release_id,i.id) AS signature
    FROM app.card_cohort c JOIN app.live_knowledge l ON l.id=c.release_id AND l.published_at IS NOT NULL
    JOIN app.knowledge_release r ON r.id=c.release_id
    JOIN app.live_item i ON i.release_id=c.release_id
    WHERE NOT EXISTS (
        SELECT FROM unnest(c.codes) v WHERE NOT EXISTS (
            SELECT FROM app.context_mapping m JOIN app.context_code x USING(release_id,topic,slot,code)
            WHERE x.item_id=i.id AND m.release_id=c.release_id AND m.answer='YES' AND m.context_code=v
        )
    );
    CREATE FUNCTION app.propose_cards(environment text) RETURNS int
    LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $$
    DECLARE created int;
    BEGIN
        PERFORM 1 FROM app.knowledge_control FOR UPDATE;
        INSERT INTO app.context_card(scope,positive_codes,signature,guide_release,guide_id,
                                     support_count,state,author_id,expires_at)
            SELECT scope,codes,signature,release_id,guide_id,supporters,'PENDING',author_id,valid_until
            FROM app.card_candidate ON CONFLICT(signature) DO NOTHING;
        GET DIAGNOSTICS created=ROW_COUNT;
        IF created>0 THEN
            INSERT INTO app.audit_event(action,resource,reason,result,trace_id,env,row_count)
            VALUES ('CARD_GENERATE','AGGREGATE','THRESHOLD','COMMITTED',gen_random_uuid(),environment,created);
        END IF;
        RETURN created;
    END $$;

    CREATE VIEW app.card_console AS
        SELECT c.id AS card_id,c.scope,c.positive_codes,c.state,c.expires_at,g.number AS guide_id,
               c.guide_release,c.guide_id AS guide_key,
               encode(sha256(convert_to(jsonb_build_array(c.id,c.signature,c.state,
                 extract(epoch FROM c.expires_at),r.content_hash,c.reviewer_id)::text,'UTF8')),'hex')
                 AS current_version
        FROM app.context_card c JOIN app.guide_number g
          ON (g.release_id,g.item)=(c.guide_release,c.guide_id)
        JOIN app.knowledge_release r ON r.id=c.guide_release
        WHERE c.support_count>=5 AND c.signature=app.card_hash(c.scope,c.positive_codes,c.guide_release,c.guide_id)
          AND c.positive_codes=ARRAY(SELECT DISTINCT code FROM unnest(c.positive_codes) code ORDER BY code)
          AND (c.state IN ('PUBLISHED','REVOKED','REJECTED') OR EXISTS(
              SELECT FROM app.card_candidate live WHERE live.signature=c.signature
          ));
    CREATE FUNCTION app.card_decide(actor uuid,card bigint,decision text,expected text,why text)
        RETURNS integer LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $$
    DECLARE c app.context_card; wanted text; target text; current_token text; live int;
    BEGIN
        wanted:=CASE WHEN decision IN ('approve','reject') THEN 'KB_REVIEWER' ELSE 'RELEASER' END;
        PERFORM 1 FROM app.principal p JOIN app.role_grant g ON g.principal_id=p.id
          WHERE p.id=actor AND p.state='ACTIVE' AND g.role=wanted FOR SHARE OF p,g;
        IF NOT FOUND THEN RETURN 403; END IF;
        PERFORM 1 FROM app.knowledge_control FOR UPDATE;
        SELECT * INTO c FROM app.context_card WHERE id=card FOR UPDATE;
        SELECT current_version INTO current_token FROM app.card_console WHERE card_id=card;
        IF current_token IS NULL THEN RETURN 404; END IF;
        IF current_token IS DISTINCT FROM expected THEN RETURN 409; END IF;
        IF actor=c.author_id OR (decision='publish' AND actor=c.reviewer_id) THEN RETURN 403; END IF;
        target:=CASE
            WHEN decision='approve' AND c.state='PENDING' THEN 'APPROVED'
            WHEN decision='reject' AND c.state IN ('PENDING','APPROVED') THEN 'REJECTED'
            WHEN decision='publish' AND c.state='APPROVED' THEN 'PUBLISHED'
            WHEN decision='revoke' AND c.state='PUBLISHED' THEN 'REVOKED' END;
        IF target IS NULL THEN RETURN 409; END IF;
        IF target IN ('APPROVED','PUBLISHED') THEN
            SELECT supporters INTO live FROM app.card_candidate
                WHERE signature=c.signature AND author_id=c.author_id;
            IF live IS NULL OR c.expires_at<=clock_timestamp() THEN RETURN 409; END IF;
        END IF;
        UPDATE app.context_card SET state=target,reason=why,support_count=coalesce(live,support_count),
            reviewer_id=CASE WHEN wanted='KB_REVIEWER' THEN actor ELSE reviewer_id END WHERE id=card;
        IF target IN ('PUBLISHED','REVOKED') THEN
            UPDATE app.knowledge_control SET epoch=epoch+1;
        END IF;
        RETURN 200;
    END $$;
    REVOKE ALL ON FUNCTION app.card_decide,app.propose_cards,app.number_guide FROM PUBLIC;
    """)
    collection()


def downgrade():
    raise RuntimeError("Restore an isolated verified backup including consent and revocation history.")


def collection():
    op.execute("""
    -- Legacy jobs lack a reviewed schedule and source revision. Never auto-start them.
    UPDATE app.collection_job SET state='STOPPED',enabled=false,reason_code='LEGACY',
        revision=revision+1,next_run_at=NULL WHERE enabled OR state IN ('RUNNING','QUEUED');
    ALTER TABLE app.collection_job
        ADD COLUMN source_revision int,
        ADD COLUMN duplicates int NOT NULL DEFAULT 0 CHECK(duplicates>=0),
        ADD COLUMN failures int NOT NULL DEFAULT 0 CHECK(failures BETWEEN 0 AND 3),
        ADD COLUMN lease_id uuid, ADD COLUMN lease_until timestamptz,
        ADD CONSTRAINT job_lease CHECK (
            (state='RUNNING' AND lease_id IS NOT NULL AND lease_until IS NOT NULL)
            OR (state<>'RUNNING' AND lease_id IS NULL AND lease_until IS NULL)
        );
    CREATE UNIQUE INDEX collection_enabled ON app.collection_job(source_id) WHERE enabled;
    CREATE INDEX collection_due ON app.collection_job(next_run_at) WHERE enabled;
    CREATE TABLE app.collection_attempt(
        lease_id uuid PRIMARY KEY,job_id uuid NOT NULL REFERENCES app.collection_job,
        started_at timestamptz NOT NULL DEFAULT clock_timestamp(), finished_at timestamptz,
        outcome text NOT NULL, content_hash app.sha256
    );
    CREATE INDEX latest_attempt ON app.collection_attempt(job_id,started_at DESC);
    CREATE TABLE app.collection_digest(
        content_hash app.sha256 PRIMARY KEY,first_seen timestamptz NOT NULL DEFAULT clock_timestamp()
    );
    CREATE VIEW app.job_console AS
        SELECT id,source_id,state,content_hash,duplicates,reason_code AS error_code,revision,
               CASE WHEN schedule IN ('HOURLY','DAILY','WEEKLY') THEN schedule END AS schedule,
               next_run_at,last_run_at,failures,
               (SELECT a.outcome FROM app.collection_attempt a WHERE a.job_id=j.id
                ORDER BY a.started_at DESC LIMIT 1) AS last_outcome,
               CASE WHEN j.content_hash IS NOT NULL THEN
                 j.content_hash IS DISTINCT FROM (SELECT s.content_hash FROM app.source s WHERE s.id=j.source_id)
               END AS changed
               FROM app.collection_job j;

    CREATE FUNCTION app.job_command(actor uuid,jid uuid,sid uuid,cadence text,expected int)
    RETURNS integer LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $$
    DECLARE src app.source; job app.collection_job;
    BEGIN
        PERFORM 1 FROM app.principal p JOIN app.role_grant g ON g.principal_id=p.id
          WHERE p.id=actor AND p.state='ACTIVE' AND g.role='RELEASER' FOR SHARE OF p,g;
        IF NOT FOUND THEN RETURN 403; END IF;
        IF sid IS NOT NULL THEN
            IF cadence IS NOT NULL AND cadence NOT IN ('HOURLY','DAILY','WEEKLY') THEN RETURN 422; END IF;
            SELECT * INTO src FROM app.source WHERE id=sid FOR SHARE;
            IF NOT FOUND THEN RETURN 404; END IF;
            IF NOT coalesce(src.state='APPROVED' AND src.expires_at>clock_timestamp() AND
                src.reviewed_at<=clock_timestamp() AND src.content_hash IS NOT NULL AND
                btrim(src.license)<>'' AND src.uri LIKE 'https://%',false) THEN RETURN 409; END IF;
            INSERT INTO app.collection_job(id,source_id,schedule,state,enabled,next_run_at,source_revision)
            VALUES(jid,sid,cadence,'QUEUED',true,clock_timestamp(),src.revision)
            ON CONFLICT DO NOTHING;
            IF NOT FOUND THEN RETURN 409; END IF;
        ELSE
            SELECT * INTO job FROM app.collection_job WHERE id=jid FOR UPDATE;
            IF NOT FOUND THEN RETURN 404; END IF;
            IF job.revision IS DISTINCT FROM expected OR NOT job.enabled THEN RETURN 409; END IF;
            UPDATE app.collection_attempt SET finished_at=clock_timestamp(),outcome='STOPPED'
              WHERE lease_id=job.lease_id AND finished_at IS NULL;
            UPDATE app.collection_job SET state='STOPPED',enabled=false,next_run_at=NULL,
                lease_id=NULL,lease_until=NULL,revision=revision+1 WHERE id=jid;
        END IF;
        RETURN 200;
    END $$;

    CREATE FUNCTION app.source_permitted(src app.source,pinned int) RETURNS boolean
    LANGUAGE sql SET search_path=pg_catalog,pg_temp AS $$
        SELECT coalesce(src.state='APPROVED' AND src.expires_at>clock_timestamp()
            AND src.reviewed_at<=clock_timestamp() AND src.revision=pinned
            AND src.content_hash IS NOT NULL AND btrim(src.license)<>'',false)
    $$;
    CREATE FUNCTION app.take_collection(environment text) RETURNS jsonb
    LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $$
    DECLARE job app.collection_job; src app.source; token uuid:=gen_random_uuid(); failed int; code text;
    BEGIN
        SELECT * INTO job FROM app.collection_job WHERE enabled AND
            ((state='QUEUED' AND next_run_at<=clock_timestamp()) OR
             (state='RUNNING' AND lease_until<=clock_timestamp()))
            ORDER BY next_run_at,id FOR UPDATE SKIP LOCKED LIMIT 1;
        IF NOT FOUND THEN RETURN NULL; END IF;
        SELECT * INTO src FROM app.source WHERE id=job.source_id FOR SHARE;
        failed:=job.failures;
        IF job.state='RUNNING' THEN
            failed:=failed+1;
            UPDATE app.collection_attempt SET outcome='LEASE_EXPIRED',finished_at=clock_timestamp()
              WHERE lease_id=job.lease_id;
        END IF;
        IF NOT app.source_permitted(src,job.source_revision) THEN code:='SOURCE_DISABLED';
        ELSIF failed>=3 THEN code:='LEASE_EXPIRED';
        END IF;
        IF code IS NOT NULL THEN
            UPDATE app.collection_job SET state='FAILED',enabled=false,failures=failed,
                lease_id=NULL,lease_until=NULL,reason_code=code,revision=revision+1,next_run_at=NULL
                WHERE id=job.id;
        ELSE
            UPDATE app.collection_job SET state='RUNNING',lease_id=token,
               lease_until=clock_timestamp()+interval '60 seconds',revision=revision+1,
               last_run_at=clock_timestamp(),failures=failed WHERE id=job.id;
            INSERT INTO app.collection_attempt(lease_id,job_id,outcome) VALUES(token,job.id,'RUNNING');
        END IF;
        INSERT INTO app.audit_event(action,resource,reason,result,trace_id,env)
        VALUES('COLLECTION_CLAIM',job.id::text,coalesce(code,'SCHEDULED'),
                CASE WHEN code IS NULL THEN 'COMMITTED' ELSE 'ERROR' END,gen_random_uuid(),environment);
        IF code IS NOT NULL THEN RETURN jsonb_build_object('error',code); END IF;
        RETURN jsonb_build_object('lease',token,'uri',src.uri);
    END $$;
    CREATE FUNCTION app.finish_collection(environment text,token uuid,observed text,problem text)
    RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $$
    DECLARE job app.collection_job; src app.source; failed int; dup int:=0; due timestamptz;
            status text; verdict text;
    BEGIN
        SELECT * INTO job FROM app.collection_job WHERE lease_id=token AND enabled
           AND state='RUNNING' FOR UPDATE;
        IF NOT FOUND OR job.lease_until<=clock_timestamp() THEN RETURN 'DISCARDED'; END IF;
        SELECT * INTO src FROM app.source WHERE id=job.source_id FOR SHARE;
        IF job.lease_until<=clock_timestamp() THEN RETURN 'DISCARDED'; END IF;
        IF NOT app.source_permitted(src,job.source_revision) THEN problem:='SOURCE_DISABLED'; END IF;
        IF problem IS NOT NULL AND problem NOT IN ('TRANSIENT','SOURCE_DISABLED','POLICY','BAD_CONTENT') THEN
            RAISE EXCEPTION 'invalid error code';
        END IF;
        IF problem IS NULL AND (observed IS NULL OR observed !~ '^[0-9a-f]{64}$') THEN
            RAISE EXCEPTION 'invalid digest';
        END IF;
        IF problem IS NULL THEN
            INSERT INTO app.collection_digest(content_hash) VALUES(observed) ON CONFLICT DO NOTHING;
            IF NOT FOUND THEN dup:=1; END IF;
            failed:=0;
            verdict:=CASE WHEN dup=1 THEN 'DUPLICATE' WHEN observed<>src.content_hash THEN 'CHANGED' ELSE 'MATCH' END;
            due:=clock_timestamp()+CASE job.schedule WHEN 'HOURLY' THEN interval '1 hour'
                WHEN 'DAILY' THEN interval '24 hours' WHEN 'WEEKLY' THEN interval '7 days' END;
            status:=CASE WHEN due IS NULL THEN 'COMPLETE' ELSE 'QUEUED' END;
        ELSE
            observed:=NULL;
            failed:=job.failures+1;
            verdict:=problem;
            IF problem='TRANSIENT' AND failed<3 THEN
                due:=clock_timestamp()+CASE WHEN failed=1 THEN interval '1 minute' ELSE interval '5 minutes' END;
                status:='QUEUED';
            ELSE status:='FAILED'; END IF;
        END IF;
        UPDATE app.collection_attempt SET outcome=verdict,finished_at=clock_timestamp(),
            content_hash=observed WHERE lease_id=token;
        UPDATE app.collection_job SET lease_id=NULL,lease_until=NULL,next_run_at=due,enabled=(due IS NOT NULL),
            state=status,reason_code=problem,revision=revision+1,failures=failed,
            duplicates=duplicates+dup,content_hash=coalesce(observed,content_hash) WHERE id=job.id;
        INSERT INTO app.audit_event(action,resource,reason,result,trace_id,env)
            VALUES('COLLECTION_RESULT',job.id::text,verdict,
            CASE WHEN problem IS NULL THEN 'COMMITTED' ELSE 'ERROR' END,gen_random_uuid(),environment);
        RETURN verdict;
    END $$;
    REVOKE ALL ON FUNCTION app.job_command,app.take_collection,app.finish_collection FROM PUBLIC;
    """)
