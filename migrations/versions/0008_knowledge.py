"""Atomic review, source validity, rollout and revocation for knowledge packages."""
from alembic import op

revision = "0008"
down_revision = "0007"
branch_labels = depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE app.knowledge_document (
            release_id text PRIMARY KEY REFERENCES app.knowledge_release,
            body text NOT NULL, decision text CHECK(decision IN ('APPROVED','REJECTED')),
            reviewed_at timestamptz, published_at timestamptz
        );
        CREATE TRIGGER immutable_document BEFORE UPDATE OF body,release_id ON app.knowledge_document
            FOR EACH ROW EXECUTE FUNCTION app.block_mutation();
        CREATE TABLE app.knowledge_control (
            singleton boolean PRIMARY KEY DEFAULT true CHECK(singleton),
            epoch bigint NOT NULL DEFAULT 0 CHECK(epoch>=0)
        );
        INSERT INTO app.knowledge_control DEFAULT VALUES;
        CREATE TRIGGER immutable_control BEFORE UPDATE OF singleton ON app.knowledge_control
            FOR EACH ROW EXECUTE FUNCTION app.block_mutation();
        CREATE TABLE app.knowledge_change (
            actor_id uuid REFERENCES app.principal, operation text, key_hash app.sha256,
            payload_hash app.sha256 NOT NULL, reply jsonb NOT NULL,
            PRIMARY KEY(actor_id,operation,key_hash)
        );
        CREATE TRIGGER immutable_knowledge_change BEFORE UPDATE OR DELETE ON app.knowledge_change
            FOR EACH ROW EXECUTE FUNCTION app.block_mutation();
        CREATE INDEX knowledge_source ON app.knowledge_item(source_uri,source_hash);
        CREATE VIEW app.knowledge_pointer AS
            SELECT c.epoch, d.release_id,
                   coalesce(r.id || '@' || r.content_hash || '@' || d.revision,'NONE@0') AS version
              FROM app.knowledge_control c LEFT JOIN app.deployment d ON d.scope='KNOWLEDGE'
              LEFT JOIN app.knowledge_release r ON r.id=d.release_id;
    """)
    # Treat a managed bank and its references as a single publication unit.
    op.execute("""
        CREATE VIEW app.live_item AS
            SELECT i.release_id,i.id,i.guide,i.source_hash,
                   least(i.expires_at,s.expires_at) AS valid_until
            FROM app.knowledge_item i JOIN app.source s
                ON s.uri=i.source_uri AND s.content_hash=i.source_hash
            WHERE s.state='APPROVED' AND s.reviewed_at<=clock_timestamp()
                AND s.expires_at>clock_timestamp() AND btrim(s.license)<>''
                AND i.revoked_at IS NULL AND i.reviewed_at<=clock_timestamp()
                AND i.expires_at>clock_timestamp() AND btrim(i.guide)<>'';
        CREATE VIEW app.live_knowledge AS
            SELECT r.id,r.content_hash,r.question_version,d.published_at,
                   least(r.valid_until,(SELECT min(i.valid_until) FROM app.live_item i
                                        WHERE i.release_id=r.id)) AS valid_until
            FROM app.knowledge_release r LEFT JOIN app.knowledge_document d ON d.release_id=r.id
            WHERE r.state='PUBLISHED' AND r.valid_until>clock_timestamp()
                AND EXISTS (SELECT 1 FROM app.live_item i WHERE i.release_id=r.id)
                AND EXISTS (SELECT 1 FROM app.question q WHERE q.release_id=r.id
                             AND btrim(q.prompt)<>'' AND btrim(q.why)<>'')
                AND (d.release_id IS NULL OR (
                    r.id=d.body::jsonb->>'id' AND r.question_version=d.body::jsonb->>'question_version'
                    AND r.valid_until=(d.body::jsonb->>'valid_until')::timestamptz AND
                    d.published_at IS NOT NULL AND d.decision='APPROVED'
                    AND r.content_hash=encode(sha256(convert_to(d.body,'UTF8')),'hex')
                    AND NOT EXISTS (
                        SELECT 1 FROM app.knowledge_item i WHERE i.release_id=r.id
                        AND NOT EXISTS (SELECT 1 FROM app.live_item l
                                        WHERE l.release_id=r.id AND l.id=i.id)
                    )
                ));
    """)
    op.execute("""
        CREATE FUNCTION app.seal_knowledge() RETURNS trigger LANGUAGE plpgsql
        SET search_path=pg_catalog,pg_temp AS $$
        DECLARE rid text;
        BEGIN
            IF TG_OP<>'INSERT' THEN
                rid := OLD.release_id;
                IF EXISTS (SELECT 1 FROM app.knowledge_document WHERE release_id=rid
                           AND published_at IS NOT NULL) THEN
                    IF TG_TABLE_NAME='knowledge_item' AND TG_OP='UPDATE'
                       AND (to_jsonb(OLD)-'revoked_at')=(to_jsonb(NEW)-'revoked_at')
                       AND to_jsonb(OLD)->>'revoked_at' IS NULL
                       AND to_jsonb(NEW)->>'revoked_at' IS NOT NULL THEN RETURN NEW; END IF;
                    RAISE EXCEPTION 'Published knowledge is immutable';
                END IF;
            END IF;
            IF TG_OP='DELETE' THEN RETURN OLD; END IF;
            IF EXISTS (SELECT 1 FROM app.knowledge_document WHERE release_id=NEW.release_id
                       AND published_at IS NOT NULL) THEN
                RAISE EXCEPTION 'Published knowledge is immutable';
            END IF;
            RETURN NEW;
        END $$
    """)
    for table in ("knowledge_item", "question", "context_code", "context_mapping"):
        op.execute(f"""CREATE TRIGGER seal_knowledge BEFORE INSERT OR UPDATE OR DELETE ON app.{table}
                    FOR EACH ROW EXECUTE FUNCTION app.seal_knowledge()""")
    op.execute("""
        CREATE FUNCTION app.check_package(doc jsonb) RETURNS void LANGUAGE plpgsql
        SET search_path=pg_catalog,pg_temp AS $$
        DECLARE entry jsonb; deadline timestamptz := (doc->>'valid_until')::timestamptz;
        BEGIN
            IF deadline IS NULL OR deadline<=clock_timestamp()
               OR coalesce(jsonb_array_length(doc->'items'),0) NOT BETWEEN 1 AND 64
               OR coalesce(jsonb_array_length(doc->'questions'),0) NOT BETWEEN 1 AND 7
               THEN RAISE SQLSTATE 'P0409'; END IF;
            FOR entry IN SELECT value FROM jsonb_array_elements(doc->'items') LOOP
                PERFORM 1 FROM app.source s WHERE s.id=(entry->>'source_id')::uuid
                  AND s.content_hash=entry->>'source_hash' AND s.state='APPROVED'
                  AND s.reviewed_at<=clock_timestamp() AND s.expires_at>clock_timestamp()
                  AND s.expires_at>=(entry->>'expires_at')::timestamptz
                  AND (entry->>'expires_at')::timestamptz>=deadline AND btrim(s.license)<>''
                  FOR SHARE;
                IF NOT FOUND THEN RAISE SQLSTATE 'P0409'; END IF;
            END LOOP;
        END $$;
        REVOKE ALL ON FUNCTION app.check_package FROM PUBLIC
    """)
    op.execute("""
        CREATE FUNCTION app.publish_package(rid text, doc jsonb) RETURNS void LANGUAGE plpgsql
        SET search_path=pg_catalog,pg_temp AS $$
        BEGIN
            IF EXISTS (SELECT 1 FROM app.knowledge_item WHERE release_id=rid)
               OR EXISTS (SELECT 1 FROM app.question WHERE release_id=rid)
               THEN RAISE SQLSTATE 'P0409'; END IF;
            INSERT INTO app.knowledge_item
                (release_id,id,source_uri,source_hash,reviewed_at,expires_at,guide)
                SELECT rid,i->>'id',s.uri,s.content_hash,d.reviewed_at,
                       (i->>'expires_at')::timestamptz,i->>'guide'
                  FROM jsonb_array_elements(doc->'items') i
                  JOIN app.source s ON s.id=(i->>'source_id')::uuid
                  JOIN app.knowledge_document d ON d.release_id=rid;
            INSERT INTO app.question
                (release_id,id,context_code,prompt,why,weight,separate_event,priority)
                SELECT rid,q->>'id',q->>'context_code',q->>'prompt',q->>'why',
                    (ARRAY[0.12,0.10,0.18,0.00,0.00,0.15,0.10])[right(q->>'context_code',1)::int],
                    coalesce((q->>'separate_event')::boolean,false),coalesce((q->>'priority')::int,100)
                  FROM jsonb_array_elements(doc->'questions') q;
            INSERT INTO app.context_code(release_id,topic,code,slot,item_id)
                SELECT rid,c->>'topic',c->>'code',(c->>'slot')::int,c->>'item_id'
                  FROM jsonb_array_elements(doc->'codes') c;
            INSERT INTO app.context_mapping
                (release_id,topic,object_key,slot,code,context_code,answer,separate_event)
                SELECT rid,c->>'topic',m->>'object_key',(c->>'slot')::int,c->>'code',
                       m->>'context_code',m->>'answer',coalesce((m->>'separate_event')::boolean,false)
                  FROM jsonb_array_elements(doc->'codes') c,
                       jsonb_array_elements(c->'mappings') m;
            UPDATE app.knowledge_document SET published_at=clock_timestamp() WHERE release_id=rid;
            UPDATE app.knowledge_release SET state='PUBLISHED' WHERE id=rid;
        END $$;
        REVOKE ALL ON FUNCTION app.publish_package FROM PUBLIC
    """)
    op.execute("""
        CREATE FUNCTION app.manage_knowledge(actor uuid, act text, request_trace uuid, data jsonb)
        RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $$
        DECLARE
            required_role text;
            why text := data->>'reason';
            idem text := encode(sha256(convert_to(data->>'idempotency_key','UTF8')),'hex');
            fingerprint text := encode(sha256(convert_to((data-'idempotency_key')::text,'UTF8')),'hex');
            prior app.knowledge_change;
            pointer app.knowledge_pointer;
            src app.source;
            kb app.knowledge_release;
            package app.knowledge_document;
            rid text;
            doc jsonb;
            expected_hash text := data->>'hash';
            target text;
            previous text;
            resulting text;
            changed boolean := false;
            result jsonb := '{"status":"ok"}'::jsonb;
        BEGIN
            required_role := CASE
                WHEN act IN ('SOURCE_REGISTER','KB_DRAFT') THEN 'KB_EDITOR'
                WHEN act='KB_REVIEW' THEN 'KB_REVIEWER'
                WHEN act IN ('SOURCE_CHANGE','KB_PUBLISH','KB_REVOKE','KB_ROLLBACK') THEN 'RELEASER'
            END;
            PERFORM 1 FROM app.principal p JOIN app.role_grant g ON g.principal_id=p.id
                WHERE p.id=actor AND p.state='ACTIVE' AND g.role=required_role FOR SHARE OF p,g;
            IF NOT FOUND THEN RAISE SQLSTATE 'P0403'; END IF;
            IF act IN ('SOURCE_REGISTER','KB_DRAFT') THEN why := 'SUBMITTED'; END IF;
            IF request_trace IS NULL OR idem IS NULL OR why IS NULL OR
               why NOT IN ('SUBMITTED','REVIEWED','QUALITY','EXPIRED','INCIDENT','RECOVERY',
                           'LICENSE','SOURCE_REVOKED','OUTDATED','CORRECTION')
               THEN RAISE SQLSTATE 'P0422'; END IF;
            -- One writer at a time, including the first publication with no deployment row.
            PERFORM 1 FROM app.knowledge_control FOR UPDATE;
            SELECT * INTO prior FROM app.knowledge_change
                WHERE actor_id=actor AND operation=act AND key_hash=idem;
            IF FOUND THEN
                IF prior.payload_hash IS DISTINCT FROM fingerprint THEN RAISE SQLSTATE 'P0409'; END IF;
                RETURN prior.reply;
            END IF;
            SELECT * INTO pointer FROM app.knowledge_pointer;
            IF act IN ('KB_PUBLISH','KB_ROLLBACK','KB_REVOKE')
               AND pointer.version IS DISTINCT FROM data->>'current_version'
               THEN RAISE SQLSTATE 'P0409'; END IF;

            IF act='SOURCE_REGISTER' THEN
                IF (data->>'expires_at')::timestamptz<=clock_timestamp()
                    THEN RAISE SQLSTATE 'P0422'; END IF;
                INSERT INTO app.source(id,uri,license,content_hash,expires_at,state)
                VALUES (gen_random_uuid(),data->>'uri',data->>'license',data->>'content_hash',
                        (data->>'expires_at')::timestamptz,'PENDING')
                RETURNING * INTO src;
            ELSIF act='SOURCE_CHANGE' THEN
                SELECT * INTO src FROM app.source WHERE id=(data->>'id')::uuid FOR UPDATE;
                IF NOT FOUND THEN RAISE SQLSTATE 'P0404'; END IF;
                IF src.revision IS DISTINCT FROM (data->>'expected_revision')::int OR NOT (
                    (src.state='PENDING' AND data->>'state' IN ('APPROVED','REJECTED')) OR
                    (src.state='APPROVED' AND data->>'state'='REVOKED'))
                    OR (data->>'state'='APPROVED' AND (src.expires_at IS NULL OR
                        src.expires_at<=clock_timestamp() OR src.content_hash IS NULL))
                    THEN RAISE SQLSTATE 'P0409'; END IF;
                previous := src.state || '@' || src.revision;
                UPDATE app.source SET state=data->>'state',revision=revision+1,reviewed_at=clock_timestamp()
                  WHERE id=src.id RETURNING * INTO src;
                changed := src.state='REVOKED';
            ELSIF act='KB_DRAFT' THEN
                doc := (data->>'diff')::jsonb;
                rid := doc->>'id';
                IF expected_hash IS DISTINCT FROM encode(sha256(convert_to(data->>'diff','UTF8')),'hex')
                   THEN RAISE SQLSTATE 'P0409'; END IF;
                PERFORM app.check_package(doc);
                INSERT INTO app.knowledge_release
                   (id,question_version,content_hash,state,author_id,valid_until)
                VALUES (rid,doc->>'question_version',expected_hash,'DRAFT',actor,
                        (doc->>'valid_until')::timestamptz) RETURNING * INTO kb;
                INSERT INTO app.knowledge_document(release_id,body) VALUES (rid,data->>'diff');
                target := rid;
                resulting := 'DRAFT@' || expected_hash;
                result := jsonb_build_object('id',rid,'question_version',kb.question_version,
                    'hash',expected_hash,'state',kb.state,'valid_until',kb.valid_until);
            ELSIF act IN ('KB_REVIEW','KB_PUBLISH','KB_ROLLBACK') THEN
                rid := CASE act WHEN 'KB_REVIEW' THEN data->>'candidate_id'
                       WHEN 'KB_PUBLISH' THEN data->>'kb'
                       ELSE split_part(data->>'target_version','@',1) END;
                IF act='KB_ROLLBACK' THEN
                    expected_hash := split_part(data->>'target_version','@',2);
                END IF;
                SELECT * INTO kb FROM app.knowledge_release WHERE id=rid FOR UPDATE;
                SELECT * INTO package FROM app.knowledge_document WHERE release_id=rid FOR UPDATE;
                IF NOT FOUND THEN RAISE SQLSTATE 'P0404'; END IF;
                doc := package.body::jsonb;
                IF kb.content_hash IS DISTINCT FROM expected_hash OR
                   expected_hash IS DISTINCT FROM encode(sha256(convert_to(package.body,'UTF8')),'hex')
                   OR rid IS DISTINCT FROM doc->>'id'
                   OR kb.question_version IS DISTINCT FROM doc->>'question_version'
                   OR kb.valid_until IS DISTINCT FROM (doc->>'valid_until')::timestamptz
                   THEN RAISE SQLSTATE 'P0409'; END IF;
                target := rid;
                IF act='KB_REVIEW' THEN
                    IF actor=kb.author_id THEN RAISE SQLSTATE 'P0403'; END IF;
                    IF kb.state<>'DRAFT' OR package.decision IS NOT NULL OR
                        data->>'decision' NOT IN ('APPROVED','REJECTED')
                        THEN RAISE SQLSTATE 'P0409'; END IF;
                    IF data->>'decision'='APPROVED' THEN PERFORM app.check_package(doc); END IF;
                    previous := kb.state || '@' || expected_hash;
                    resulting := (data->>'decision') || '@' || expected_hash;
                    UPDATE app.knowledge_document SET decision=data->>'decision',reviewed_at=clock_timestamp()
                      WHERE release_id=rid;
                    UPDATE app.knowledge_release SET reviewer_id=actor,
                        state=CASE WHEN data->>'decision'='APPROVED' THEN 'APPROVED' ELSE 'DRAFT' END
                      WHERE id=rid;
                ELSE
                    IF kb.author_id=kb.reviewer_id OR kb.reviewer_id IS NULL OR
                        package.decision IS DISTINCT FROM 'APPROVED' OR pointer.release_id=rid
                        THEN RAISE SQLSTATE 'P0409'; END IF;
                    PERFORM app.check_package(doc);
                    IF act='KB_PUBLISH' THEN
                        IF kb.state<>'APPROVED' OR package.published_at IS NOT NULL OR
                           kb.question_version IS DISTINCT FROM data->>'questions'
                           THEN RAISE SQLSTATE 'P0409'; END IF;
                        PERFORM app.publish_package(rid,doc);
                    ELSIF kb.state<>'PUBLISHED' OR package.published_at IS NULL THEN
                        RAISE SQLSTATE 'P0409';
                    END IF;
                    INSERT INTO app.deployment AS live(scope,release_id,revision)
                        VALUES ('KNOWLEDGE',rid,1) ON CONFLICT (scope)
                        DO UPDATE SET release_id=excluded.release_id,revision=live.revision+1;
                    IF NOT EXISTS (SELECT 1 FROM app.live_knowledge WHERE id=rid)
                        THEN RAISE SQLSTATE 'P0409'; END IF;
                    previous := pointer.version;
                    SELECT version INTO resulting FROM app.knowledge_pointer;
                    changed := true;
                END IF;
            ELSIF act='KB_REVOKE' THEN
                rid := data->>'release_id';
                target := data->>'target_id';
                previous := pointer.version;
                IF data->>'scope'='RELEASE' AND target=rid THEN
                    UPDATE app.knowledge_release SET state='REVOKED'
                        WHERE id=rid AND state IN ('APPROVED','PUBLISHED');
                ELSIF data->>'scope'='ITEM' THEN
                    UPDATE app.knowledge_item SET revoked_at=clock_timestamp()
                        WHERE release_id=rid AND id=target AND revoked_at IS NULL;
                ELSIF data->>'scope'='CARD' THEN
                    UPDATE app.context_card SET state='REVOKED',reason=why
                        WHERE guide_release=rid AND id::text=target AND state='PUBLISHED';
                ELSE
                    RAISE SQLSTATE 'P0422';
                END IF;
                IF NOT FOUND THEN RAISE SQLSTATE 'P0409'; END IF;
                target := rid || '/' || (data->>'scope') || '/' || target;
                changed := true;
            END IF;
            IF act IN ('SOURCE_REGISTER','SOURCE_CHANGE') THEN
                target := src.id::text;
                resulting := src.state || '@' || src.revision;
                result := to_jsonb(src)-'reviewed_at';
            END IF;
            IF changed THEN
                UPDATE app.knowledge_control SET epoch=epoch+1;
                IF act IN ('SOURCE_CHANGE','KB_REVOKE') THEN
                    UPDATE app.deployment SET revision=revision+1 WHERE scope='KNOWLEDGE';
                    -- Invalidate the advice cache synchronously, including card citations.
                    IF act='SOURCE_CHANGE' THEN
                        DELETE FROM app.advice a USING app.knowledge_item i
                            WHERE i.release_id=a.release_id AND i.source_uri=src.uri;
                    ELSE
                        DELETE FROM app.advice WHERE release_id=rid;
                        SELECT version INTO resulting FROM app.knowledge_pointer;
                        result := jsonb_build_object('epoch',pointer.epoch+1);
                    END IF;
                END IF;
            END IF;
            INSERT INTO app.audit_event
                (actor_id,action,resource,reason,before_version,after_version,trace_id,result)
            VALUES (actor,act,target,why,previous,resulting,request_trace,'COMMITTED');
            INSERT INTO app.knowledge_change VALUES (actor,act,idem,fingerprint,result);
            RETURN result;
        END $$;
        REVOKE ALL ON FUNCTION app.manage_knowledge FROM PUBLIC
    """)


def downgrade():
    raise RuntimeError("Restore a verified backup and reconcile revocations before serving.")
