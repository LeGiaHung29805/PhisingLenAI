"""Private operations, reviewed quality signals and incident lifecycle.

One application database per environment, as for deployment and assessment.
Worker, API and migration owner have different privileges.
"""

from alembic import op

revision = "0011"
down_revision = "0010"
branch_labels = depends_on = None


def upgrade():
    op.execute("""
        -- The OIDC access token's issued-at is checked against any later role/state change.
        ALTER TABLE app.principal ADD COLUMN privileges_changed_at timestamptz;
        CREATE FUNCTION app.stamp_privileges() RETURNS trigger
        LANGUAGE plpgsql SET search_path=pg_catalog,pg_temp AS $$
        BEGIN
            NEW.privileges_changed_at:=clock_timestamp();
            RETURN NEW;
        END $$;
        CREATE TRIGGER ops_privilege_stamp BEFORE UPDATE OF revision,state ON app.principal
            FOR EACH ROW WHEN (NEW.revision<>OLD.revision OR NEW.state<>OLD.state)
            EXECUTE FUNCTION app.stamp_privileges();
        CREATE INDEX ops_trace_window ON app.trace_event(env,occurred_at DESC,trace_id)
            WHERE schema_version=1;
        CREATE INDEX ops_trace_attempt ON app.trace_event(env,attempt_id,seq);
        CREATE INDEX ops_ledger_reserved ON app.llm_reservation(reserved_at);
        CREATE INDEX ops_ledger_sent ON app.llm_reservation(sent_at) WHERE sent_count=1;
        CREATE INDEX ops_feedback_order ON app.feedback(created_at DESC,id DESC);
        CREATE INDEX ops_audit_trace ON app.audit_event(trace_id);
        CREATE INDEX ops_audit_order ON app.audit_event(created_at DESC,id DESC);
        -- Capture ingress independently from the event stream. No request arguments or account IDs.
        CREATE TABLE app.ops_ingress (
            attempt_id uuid PRIMARY KEY, env text NOT NULL, operation text NOT NULL,
            received_at timestamptz NOT NULL
        );
        CREATE INDEX ops_ingress_window ON app.ops_ingress(env,received_at DESC);
        CREATE INDEX ops_event_critical ON app.trace_event(env,ingested_at)
          WHERE schema_version=1 AND stage IN ('request_finished','dispatch_committed');
        CREATE INDEX ops_event_ingress ON app.trace_event(attempt_id,env,ingested_at)
            INCLUDE (occurred_at) WHERE schema_version=1;
        CREATE INDEX ops_event_root ON app.trace_event(env,root_trace_id,stage,occurred_at);
        CREATE INDEX ops_assessment_window ON app.assessment(created_at DESC);
        ALTER TABLE app.audit_event
            ADD COLUMN actor_role text,
            ADD COLUMN access_purpose text,
            ADD COLUMN ticket_id uuid,
            ADD COLUMN env text,
            ADD COLUMN selection_hash char(64),
            ADD COLUMN row_count integer CHECK(row_count >= 0);
        CREATE FUNCTION app.contextual_audit() RETURNS trigger
        LANGUAGE plpgsql SET search_path=pg_catalog,pg_temp AS $$
        BEGIN
            NEW.env:=coalesce(NEW.env,nullif(current_setting('pla.environment',true),''));
            NEW.actor_role:=coalesce(NEW.actor_role,nullif(current_setting('pla.actor_role',true),''));
            RETURN NEW;
        END $$;
        CREATE TRIGGER ops_contextual_audit BEFORE INSERT ON app.audit_event
            FOR EACH ROW EXECUTE FUNCTION app.contextual_audit();
        -- Never grant API SELECT on audit_event. Exclude actor, target, ticket, and old/new payloads.
        CREATE TABLE app.audit_namespace (
            singleton boolean PRIMARY KEY DEFAULT true CHECK(singleton),
            activated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
            salt uuid NOT NULL DEFAULT gen_random_uuid()
        );
        INSERT INTO app.audit_namespace DEFAULT VALUES;
        -- Opaque correlation handles, scoped to this deployment. They never authorize an operation.
        CREATE VIEW app.audit_projection WITH (security_barrier=true) AS
            SELECT id, created_at, env, action, actor_role, access_purpose, reason, result,
                   trace_id, row_count,
                   left(encode(sha256(convert_to(n.salt::text||env||'/actor/'||actor_id::text,
                        'UTF8')),'hex'),24) AS actor_ref,
                   left(encode(sha256(convert_to(n.salt::text||env||'/resource/'||resource,
                        'UTF8')),'hex'),24) AS resource_ref,
                   CASE WHEN resource IN ('RAG','EXPLAIN','MODEL_B1','MODEL_B3') THEN resource END AS component,
                   CASE WHEN before_version ~ '^[A-Za-z0-9_@.-]{1,160}$' THEN before_version END AS before_version,
                   CASE WHEN after_version ~ '^[A-Za-z0-9_@.-]{1,160}$' THEN after_version END AS after_version
              FROM app.audit_event CROSS JOIN app.audit_namespace n;
        CREATE TABLE app.access_ticket (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            actor_id uuid NOT NULL REFERENCES app.principal,
            actor_revision integer NOT NULL CHECK(actor_revision >= 0),
            actor_role text NOT NULL CHECK(actor_role IN ('SUPPORT','AUDITOR','RELEASER')),
            env text NOT NULL,
            purpose text NOT NULL CHECK(purpose IN
                ('SUPPORT_CASE','INCIDENT','AUDIT','QUALITY_REVIEW')),
            root_trace_id uuid,
            subject_id uuid REFERENCES app.principal,
            issued_at timestamptz NOT NULL DEFAULT clock_timestamp(),
            expires_at timestamptz NOT NULL, revoked_at timestamptz,
            CHECK(expires_at > issued_at AND expires_at <= issued_at + interval '24 hours'),
            CHECK((purpose='SUPPORT_CASE' AND actor_role='SUPPORT'
                   AND num_nonnulls(root_trace_id,subject_id)=1)
                OR (purpose='INCIDENT' AND actor_role IN ('SUPPORT','RELEASER')
                    AND num_nonnulls(root_trace_id,subject_id)=0)
                OR (purpose IN ('AUDIT','QUALITY_REVIEW') AND actor_role='AUDITOR'
                    AND num_nonnulls(root_trace_id,subject_id)=0))
        );
        CREATE TRIGGER immutable_ticket_id BEFORE UPDATE OF id ON app.access_ticket
          FOR EACH ROW EXECUTE FUNCTION app.block_mutation();
        CREATE INDEX ticket_ttl ON app.access_ticket(expires_at);
        CREATE VIEW app.ops_grounding WITH (security_barrier=true) AS
        SELECT a.id AS assessment_id,
               s.coverage->>'source' AS input_kind,
               (m.xai ? 'xai_unavailable') IS TRUE AS unavailable,
               (m.xai ? 'attribution') IS TRUE AS ranked,
               signals.total,signals.grounded,signals.dangling,labels.abstained,labels.predicted
          FROM app.assessment a
          JOIN app.snapshot s ON s.id=a.snapshot_id
          JOIN app.assessment_manifest m ON m.assessment_id=a.id
          CROSS JOIN LATERAL (
              SELECT count(*) AS total,count(e.id) AS grounded,
                     count(*) FILTER(WHERE term->>'evidence_id' IS NOT NULL AND e.id IS NULL) AS dangling
                FROM jsonb_array_elements(m.xai->'attribution') term
                LEFT JOIN app.evidence e ON e.assessment_id=a.id AND e.snapshot_id=s.id
                    AND e.id=term->>'evidence_id' AND length(e.locator)>0
                    AND e.source_hash=CASE WHEN e.source='HTML' THEN s.html_hash ELSE s.input_hash END
          ) signals
          CROSS JOIN LATERAL (
              SELECT count(*) AS predicted,count(*) FILTER(WHERE value='ABSTAIN') AS abstained
                FROM app.predicted_label WHERE assessment_id=a.id
          ) labels;
        -- A cursor stores only a bounded, redacted projection. Never store request bodies.
        CREATE TABLE app.ops_snapshot (
            id uuid PRIMARY KEY, actor_id uuid NOT NULL REFERENCES app.principal,
            binding char(64) NOT NULL, payload jsonb NOT NULL,
            nonce bytea NOT NULL CHECK(octet_length(nonce)=32),
            as_of timestamptz NOT NULL, expires_at timestamptz NOT NULL,
            CHECK(expires_at <= as_of + interval '15 minutes')
        );
        CREATE INDEX ops_cursor_ttl ON app.ops_snapshot(expires_at);
        CREATE FUNCTION app.expire_operations() RETURNS integer
        LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $$
        DECLARE removed integer;
        BEGIN
            DELETE FROM app.trace_event WHERE id IN (
                SELECT id FROM app.trace_event
                 WHERE coalesce(occurred_at,created_at)<statement_timestamp()-interval '30 days'
                 ORDER BY id LIMIT 10000 FOR UPDATE SKIP LOCKED);
            GET DIAGNOSTICS removed=ROW_COUNT;
            DELETE FROM app.ops_ingress WHERE received_at<statement_timestamp()-interval '30 days';
            DELETE FROM app.trace_reference WHERE recorded_at<statement_timestamp()-interval '30 days';
            DELETE FROM app.ops_context_reply WHERE recorded_at<statement_timestamp()-interval '30 days';
            DELETE FROM app.ops_proposal_close WHERE closed_at<statement_timestamp()-interval '30 days';
            DELETE FROM app.ops_delivery WHERE received_at<statement_timestamp()-interval '30 days';
            DELETE FROM app.access_ticket WHERE expires_at<statement_timestamp()-interval '90 days';
            DELETE FROM app.ops_export WHERE expires_at<=statement_timestamp();
            DELETE FROM app.ops_snapshot WHERE expires_at<=statement_timestamp();
            DELETE FROM app.ops_receipt WHERE created_at<statement_timestamp()-interval '24 hours';
            RETURN removed;
        END $$;
        REVOKE ALL ON FUNCTION app.expire_operations FROM PUBLIC;
        CREATE TABLE app.ops_receipt (
            actor_id uuid NOT NULL REFERENCES app.principal, key_hash char(64) NOT NULL,
            payload_hash char(64) NOT NULL, response jsonb NOT NULL,
            created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
            PRIMARY KEY(actor_id,key_hash)
        );
        CREATE TABLE app.ops_export (
            id uuid PRIMARY KEY, actor_id uuid NOT NULL REFERENCES app.principal,
            ticket_id uuid NOT NULL, env text NOT NULL, digest char(64) NOT NULL,
            payload text NOT NULL, created_at timestamptz NOT NULL, expires_at timestamptz NOT NULL,
            downloaded_at timestamptz,
            CHECK(expires_at <= created_at + interval '15 minutes')
        );
        CREATE INDEX ops_export_ttl ON app.ops_export(expires_at);
        -- The migration owner imports independently adjudicated delayed labels only.
        -- Deleting history removes its private join. Reference bins contain counts only.
        CREATE TABLE app.ops_publication (
            digest app.sha256 PRIMARY KEY, env text NOT NULL,
            reviewer_id uuid NOT NULL REFERENCES app.principal,
            verifier_id uuid NOT NULL REFERENCES app.principal,
            published_at timestamptz NOT NULL DEFAULT clock_timestamp(),
            CHECK(reviewer_id<>verifier_id)
        );
        CREATE TABLE app.reviewed_outcome (
            assessment_id uuid PRIMARY KEY REFERENCES app.assessment ON DELETE CASCADE,
            is_phishing boolean NOT NULL, adjudicated_at timestamptz NOT NULL,
            source text NOT NULL CHECK(source IN ('INDEPENDENT_REVIEW','VERIFIED_INCIDENT')),
            group_digest app.sha256 NOT NULL, reviewer_id uuid NOT NULL REFERENCES app.principal,
            verifier_id uuid NOT NULL REFERENCES app.principal, CHECK(reviewer_id<>verifier_id)
        );
        CREATE TABLE app.drift_reference (
            bundle_id text PRIMARY KEY REFERENCES app.model_bundle,
            reference_version text NOT NULL, bins integer[10] NOT NULL,
            threshold app.probability NOT NULL, dom_share app.probability NOT NULL,
            frozen_at timestamptz NOT NULL,
            CHECK(array_ndims(bins)=1 AND cardinality(bins)=10 AND 0<=ALL(bins)
                AND array_position(bins,NULL) IS NULL AND 0<ANY(bins))
        );
        -- Publish a reviewed run card, never a connection into research.* from the API.
        CREATE TABLE app.run_card (
            run_id text PRIMARY KEY CHECK (run_id ~ '^[A-Za-z0-9][A-Za-z0-9_.-]{0,79}$'),
            bundle_id text NOT NULL REFERENCES app.model_bundle,
            data_card app.sha256 NOT NULL, published_at timestamptz NOT NULL DEFAULT clock_timestamp(),
            recall app.probability, fpr app.probability, coverage app.probability
        );
        ALTER TABLE app.verification_session ADD COLUMN opened_at timestamptz;
        ALTER TABLE app.verification_session ALTER COLUMN opened_at SET DEFAULT clock_timestamp();
        CREATE INDEX ops_session_window ON app.verification_session(opened_at DESC);
        -- Same precedence as verification.policy.latest. A changed slot tombstones its former
        -- mapping, even if that value first came from a structured question.
        CREATE FUNCTION app.ops_session_counts(sid uuid)
        RETURNS TABLE(confirmed bigint, unknown bigint)
        LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $$
            WITH changes AS (
                SELECT q.context_code,a.revision,a.answer
                  FROM app.answer_revision a JOIN app.question q
                    ON (q.release_id,q.id)=(a.release_id,a.question_id)
                 WHERE a.session_id=sid
                UNION ALL
                SELECT fact.code,e.revision,fact.answer FROM app.context_event e
                  LEFT JOIN app.context_event p ON p.event_id=e.previous_id
                  LEFT JOIN app.context_mapping old
                    ON (old.release_id,old.topic,old.object_key,old.slot,old.code)=
                       (p.release_id,p.topic,p.object_key,p.slot,p.code)
                  LEFT JOIN app.context_mapping m
                    ON (m.release_id,m.topic,m.object_key,m.slot,m.code)=
                       (e.release_id,e.topic,e.object_key,e.slot,e.code)
                 CROSS JOIN LATERAL (VALUES
                      (m.context_code,m.answer),
                      (CASE WHEN old.context_code IS DISTINCT FROM m.context_code THEN old.context_code END,NULL)
                 ) fact(code,answer)
                 WHERE e.session_id=sid AND fact.code IS NOT NULL
            ), heads AS (
                SELECT DISTINCT ON (context_code) answer FROM changes ORDER BY context_code,revision DESC
            )
            SELECT count(answer),count(*) FILTER(WHERE answer='UNKNOWN') FROM heads
        $$;
        REVOKE ALL ON FUNCTION app.ops_session_counts FROM PUBLIC;
        ALTER TABLE app.context_outbox ADD COLUMN enqueued_at timestamptz;
        ALTER TABLE app.context_outbox ALTER COLUMN enqueued_at SET DEFAULT clock_timestamp();
        -- One redacted decision per response, pinned at the time of that attempt.
        -- It follows session erasure, unlike the retained send budget.
        CREATE TABLE app.trace_reference (
            attempt_id uuid PRIMARY KEY, session_id uuid REFERENCES app.verification_session ON DELETE CASCADE,
            revision integer NOT NULL CHECK(revision>=0), epoch bigint,
            turn_count integer NOT NULL CHECK(turn_count>=0),
            question_id text, state text NOT NULL, advice_mode text, citations text[] NOT NULL,
            recorded_at timestamptz NOT NULL DEFAULT clock_timestamp()
        );
        CREATE INDEX trace_reference_session ON app.trace_reference(session_id,revision);
        -- Link a pending proposal to the producing attempt only while it is live.
        -- After closure keep only the attempt and disposition, never the proposal,
        -- choice, subject, release, revision or session identifier.
        ALTER TABLE app.context_proposal ADD COLUMN ops_attempt_id uuid;
        CREATE UNIQUE INDEX ops_proposal_attempt ON app.context_proposal(ops_attempt_id)
            WHERE ops_attempt_id IS NOT NULL;
        CREATE TABLE app.ops_proposal_close (
            attempt_id uuid PRIMARY KEY,
            expires_at timestamptz NOT NULL,
            closed_at timestamptz NOT NULL,
            disposition text NOT NULL CHECK(disposition IN ('CONFIRMED','EXPIRED','INVALIDATED'))
        );
        CREATE INDEX ops_proposal_close_age ON app.ops_proposal_close(closed_at);
        CREATE FUNCTION app.close_proposal_metric() RETURNS trigger
        LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $$
        DECLARE
            closed timestamptz := clock_timestamp();
        BEGIN
            INSERT INTO app.ops_proposal_close(attempt_id,expires_at,closed_at,disposition)
            VALUES (OLD.ops_attempt_id,OLD.expires_at,closed,CASE
                WHEN EXISTS(SELECT FROM app.context_receipt r
                            WHERE r.session_id=OLD.session_id AND r.proposal_id=OLD.proposal_id)
                THEN 'CONFIRMED'
                WHEN OLD.expires_at<=closed THEN 'EXPIRED'
                ELSE 'INVALIDATED'
            END)
            ON CONFLICT DO NOTHING;
            RETURN OLD;
        EXCEPTION WHEN OTHERS THEN
            -- An unavailable counter must not block a withdrawal or a purge.
            -- Missing outcomes remain UNKNOWN and make the dashboard partial.
            RETURN OLD;
        END $$;
        REVOKE ALL ON FUNCTION app.close_proposal_metric() FROM PUBLIC;
        CREATE TRIGGER observe_proposal_close AFTER DELETE ON app.context_proposal
            FOR EACH ROW WHEN (OLD.ops_attempt_id IS NOT NULL)
            EXECUTE FUNCTION app.close_proposal_metric();
        CREATE VIEW app.ops_proposal_lifecycle WITH (security_barrier=true) AS
            SELECT ops_attempt_id AS attempt_id,expires_at,NULL::timestamptz AS closed_at,
                   NULL::text AS disposition FROM app.context_proposal WHERE ops_attempt_id IS NOT NULL
            UNION ALL
            SELECT attempt_id,expires_at,closed_at,disposition FROM app.ops_proposal_close;

        -- Confirm returns a receipt only. Claim the first successful reply for that
        -- exact revision once, even if the owner opens it on two workers. Purging
        -- the fact severs this link, leaving only the bounded telemetry attempt.
        CREATE TABLE app.ops_context_reply (
            attempt_id uuid PRIMARY KEY,
            event_id uuid UNIQUE REFERENCES app.context_event(event_id) ON DELETE SET NULL,
            recorded_at timestamptz NOT NULL DEFAULT clock_timestamp()
        );
        CREATE INDEX ops_context_reply_age ON app.ops_context_reply(recorded_at);
        CREATE FUNCTION app.erase_trace_references() RETURNS trigger
        LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $$
        BEGIN
            DELETE FROM app.trace_reference WHERE session_id=NEW.id;
            UPDATE app.ops_context_reply SET event_id=NULL
             WHERE event_id IN (SELECT event_id FROM app.context_event WHERE session_id=NEW.id);
            RETURN NEW;
        END $$;
        REVOKE ALL ON FUNCTION app.erase_trace_references() FROM PUBLIC;
        CREATE TRIGGER erase_expired_trace_references AFTER UPDATE OF state ON app.verification_session
            FOR EACH ROW WHEN (NEW.state='EXPIRED') EXECUTE FUNCTION app.erase_trace_references();
        CREATE TABLE app.ops_delivery (
            assessment_id uuid PRIMARY KEY REFERENCES app.llm_reservation(assessment_id),
            trace_id uuid NOT NULL, env text NOT NULL,
            received_at timestamptz NOT NULL DEFAULT clock_timestamp(),
            late boolean NOT NULL, validated boolean NOT NULL,
            elapsed_ms integer NOT NULL CHECK(elapsed_ms>=0)
        );
        CREATE INDEX ops_delivery_trace ON app.ops_delivery(env,trace_id);
        CREATE TABLE app.ops_heartbeat (
            env text PRIMARY KEY, completed_at timestamptz NOT NULL,
            config_version text NOT NULL, invalid_events integer NOT NULL CHECK(invalid_events>=0),
            partial boolean NOT NULL
        );
        CREATE TABLE app.ops_signal (
            env text NOT NULL, rule text NOT NULL, version text NOT NULL, severity text NOT NULL,
            status text NOT NULL CHECK(status IN ('NORMAL','FIRING','INSUFFICIENT')),
            observed double precision, sample integer NOT NULL, assessed_at timestamptz NOT NULL,
            PRIMARY KEY(env,rule,version)
        );
        CREATE TABLE app.ops_violation (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(), env text NOT NULL,
            rule text NOT NULL CHECK(rule IN ('ACCESS_BREACH','P1_CHANGED','EVIDENCE_MISMATCH',
                'REVOKED_SOURCE_USED','DUPLICATE_DISPATCH','PRIVACY_BREACH','MISSING_AUDIT')),
            detected_at timestamptz NOT NULL DEFAULT clock_timestamp()
        );
        CREATE TABLE app.ops_incident (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(), env text NOT NULL,
            rule text NOT NULL, version text NOT NULL, severity text NOT NULL
                CHECK(severity IN ('P0','P1','P2')),
            owner_role text NOT NULL, state text NOT NULL DEFAULT 'OPEN'
                CHECK(state IN ('OPEN','ACKNOWLEDGED','MITIGATED','RESOLVED')),
            revision integer NOT NULL DEFAULT 0,
            first_seen timestamptz NOT NULL, last_seen timestamptz NOT NULL,
            occurrences integer NOT NULL DEFAULT 1 CHECK(occurrences>0),
            checked_at timestamptz NOT NULL, last_bucket timestamptz NOT NULL,
            healthy_windows integer NOT NULL DEFAULT 0 CHECK(healthy_windows>=0),
            healthy_since timestamptz,
            observed double precision, sample integer CHECK(sample>=0),
            acknowledged_by uuid REFERENCES app.principal,
            mitigated_by uuid REFERENCES app.principal, evidence_id uuid,
            resolved_at timestamptz, CHECK(first_seen<=last_seen)
        );
        -- API may acknowledge the mitigation. Only the collector can accumulate proof of recovery.
        CREATE FUNCTION app.restart_health_checks() RETURNS trigger
        LANGUAGE plpgsql SET search_path=pg_catalog,pg_temp AS $$
        BEGIN
            NEW.healthy_windows:=0;
            NEW.checked_at:=clock_timestamp();
            NEW.healthy_since:=NEW.checked_at;
            RETURN NEW;
        END $$;
        CREATE TRIGGER restart_health_checks BEFORE UPDATE OF state ON app.ops_incident
          FOR EACH ROW WHEN (NEW.state='MITIGATED' AND OLD.state<>'MITIGATED')
          EXECUTE FUNCTION app.restart_health_checks();
        CREATE UNIQUE INDEX ops_open_rule ON app.ops_incident(env,rule,version)
            WHERE state <> 'RESOLVED';
        CREATE INDEX ops_incident_order ON app.ops_incident(env,last_seen DESC,id DESC);
        CREATE TABLE app.ops_transition (
            incident_id uuid REFERENCES app.ops_incident, revision integer NOT NULL,
            state text NOT NULL, reason text NOT NULL, changed_at timestamptz NOT NULL,
            trace_id uuid NOT NULL, evidence_id uuid, PRIMARY KEY(incident_id,revision)
        );
        CREATE TRIGGER ops_immutable_transition BEFORE UPDATE OR DELETE ON app.ops_transition
            FOR EACH ROW EXECUTE FUNCTION app.block_mutation();
        -- A generic audit INSERT by the application cannot attest an external repair.
        -- Only the identity desk can attach a signed-off hash to an incident or smoke check.
        CREATE TABLE app.ops_attestation (
            trace_id uuid PRIMARY KEY, env text NOT NULL,
            action text NOT NULL CHECK(action IN ('SMOKE_RAG','SMOKE_EXPLAIN','OPS_REPAIR','RESOLUTION_CHECK')),
            incident_id uuid REFERENCES app.ops_incident,
            reviewer_id uuid NOT NULL REFERENCES app.principal,
            reviewer_revision integer NOT NULL,
            sha256 text NOT NULL CHECK(sha256 ~ '^[a-f0-9]{64}$'),
            CHECK((action IN ('OPS_REPAIR','RESOLUTION_CHECK'))=(incident_id IS NOT NULL))
        );
        CREATE TRIGGER ops_immutable_attestation BEFORE UPDATE OR DELETE ON app.ops_attestation
            FOR EACH ROW EXECUTE FUNCTION app.block_mutation();
        CREATE TABLE app.releaser_proposal (
            target_id uuid PRIMARY KEY REFERENCES app.principal,
            target_revision int NOT NULL, roles text[] NOT NULL,
            proposer_id uuid NOT NULL REFERENCES app.principal,
            proposer_revision int NOT NULL, expires_at timestamptz NOT NULL,
            CHECK(proposer_id<>target_id AND 'RELEASER'=ANY(roles))
        );
        -- Keep the original write/CAS/audit primitive private, even on a database
        -- whose API role already received the 0003 grant.
        ALTER FUNCTION app.change_principal RENAME TO apply_principal;
        DO $$
        DECLARE grantee_name text;
        BEGIN
            FOR grantee_name IN
                SELECT rolname FROM pg_roles r WHERE EXISTS (
                    SELECT FROM pg_proc f, aclexplode(f.proacl) a
                    WHERE f.oid='app.apply_principal'::regproc
                      AND a.grantee=r.oid AND r.oid<>f.proowner)
            LOOP
                EXECUTE format('REVOKE EXECUTE ON FUNCTION app.apply_principal FROM %I',grantee_name);
            END LOOP;
        END $$;
        CREATE FUNCTION app.change_principal(actor uuid,target uuid,expected int,reason_code text,
            request_trace uuid,new_state text,new_roles text[]) RETURNS int
        LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $$
        DECLARE v int;
        BEGIN
            IF actor=target THEN RETURN -403; END IF;
            PERFORM pg_advisory_xact_lock(110024);
            PERFORM 1 FROM app.principal WHERE id IN (actor,target) ORDER BY id FOR UPDATE;
            IF 'RELEASER'=ANY(new_roles) AND NOT EXISTS (
                SELECT FROM app.role_grant WHERE principal_id=target AND role='RELEASER')
            THEN
                IF NOT EXISTS (
                    SELECT FROM app.releaser_proposal p
                    JOIN app.principal r ON r.id=p.proposer_id AND r.revision=p.proposer_revision
                    JOIN app.role_grant g ON g.principal_id=r.id AND g.role='RELEASER'
                    WHERE p.target_id=target AND p.target_revision=expected
                      AND r.state='ACTIVE' AND p.proposer_id<>actor AND p.expires_at>clock_timestamp()
                      AND p.roles=ARRAY(SELECT unnest(new_roles) ORDER BY 1)
                ) THEN RETURN -403; END IF;
            END IF;
            v := app.apply_principal(actor,target,expected,reason_code,request_trace,new_state,new_roles);
            IF v>=0 THEN DELETE FROM app.releaser_proposal WHERE target_id=target; END IF;
            RETURN v;
        END $$;
        CREATE FUNCTION app.propose_releaser(actor uuid,target uuid,expected int,new_roles text[])
            RETURNS int LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $$
        BEGIN
            IF actor=target OR new_roles IS NULL OR NOT ('RELEASER'=ANY(new_roles))
                THEN RETURN -403; END IF;
            PERFORM pg_advisory_xact_lock(110024);
            PERFORM 1 FROM app.principal WHERE id IN (actor,target) ORDER BY id FOR UPDATE;
            IF NOT EXISTS (SELECT FROM app.principal p JOIN app.role_grant g ON p.id=g.principal_id
                WHERE p.id=actor AND p.state='ACTIVE' AND g.role='RELEASER') THEN RETURN -403; END IF;
            IF NOT EXISTS (SELECT FROM app.principal WHERE id=target AND revision=expected)
                OR EXISTS (SELECT FROM app.role_grant WHERE principal_id=target AND role='RELEASER')
                THEN RETURN -409; END IF;
            DELETE FROM app.releaser_proposal WHERE target_id=target AND expires_at<=clock_timestamp();
            INSERT INTO app.releaser_proposal
              SELECT target,expected,ARRAY(SELECT unnest(new_roles) ORDER BY 1),
                     actor,revision,clock_timestamp()+interval '24 hours'
                FROM app.principal WHERE id=actor ON CONFLICT DO NOTHING;
            IF NOT FOUND THEN RETURN -409; END IF;
            RETURN expected;
        END $$;
        REVOKE ALL ON FUNCTION app.apply_principal,app.change_principal,app.propose_releaser FROM PUBLIC;
        CREATE TABLE app.ops_control (
            env text PRIMARY KEY, rag_enabled boolean NOT NULL DEFAULT true,
            explain_enabled boolean NOT NULL DEFAULT true,
            revision integer NOT NULL DEFAULT 0, updated_at timestamptz NOT NULL DEFAULT clock_timestamp()
        );
        -- No write access to feedback content, trace rows, P1, roles or labels from the UI.
        CREATE FUNCTION app.review_feedback(who uuid, item uuid, decision text) RETURNS integer
        LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $$
        BEGIN
            IF decision IS NULL OR decision NOT IN ('REVIEWED','REJECTED') THEN RETURN -422; END IF;
            IF NOT EXISTS (SELECT FROM app.principal p JOIN app.role_grant g ON p.id=g.principal_id
                       WHERE p.id=who AND p.state='ACTIVE' AND g.role IN ('SUPPORT','KB_REVIEWER'))
            THEN RETURN -403; END IF;
            UPDATE app.feedback SET state=decision
                WHERE id=item AND state='PENDING' AND owner_id IS DISTINCT FROM who;
            IF FOUND THEN RETURN 1; END IF;
            IF EXISTS (SELECT FROM app.feedback WHERE id=item AND owner_id=who) THEN RETURN -403; END IF;
            IF EXISTS (SELECT FROM app.feedback WHERE id=item) THEN RETURN -409; END IF;
            RETURN -404;
        END $$;
        REVOKE ALL ON FUNCTION app.review_feedback FROM PUBLIC;
    """)


def downgrade():
    raise RuntimeError("Restore a verified backup. Do not discard incident or disclosure records.")
