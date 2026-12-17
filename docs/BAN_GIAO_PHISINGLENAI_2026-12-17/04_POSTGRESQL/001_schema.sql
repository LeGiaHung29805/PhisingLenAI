-- Design baseline; apply once to an EMPTY development database. No DROP commands.
BEGIN;
CREATE SCHEMA app;
CREATE SCHEMA research;
CREATE DOMAIN app.sha256 AS text CHECK (VALUE ~ '^[0-9a-f]{64}$');
CREATE DOMAIN app.probability AS numeric CHECK (VALUE >= 0 AND VALUE <= 1);
CREATE TABLE app.principal (
 id uuid PRIMARY KEY, subject text NOT NULL UNIQUE,
 state text NOT NULL DEFAULT 'ACTIVE' CHECK (state IN ('ACTIVE','DISABLED')),
 created_at timestamptz NOT NULL DEFAULT now(), revision integer NOT NULL DEFAULT 0 CHECK(revision>=0)
);
CREATE TABLE app.role_grant (
 principal_id uuid REFERENCES app.principal, role text NOT NULL CHECK
 (role IN ('USER','SUPPORT','KB_EDITOR','KB_REVIEWER','RELEASER','ML_ENGINEER','AUDITOR')),
 PRIMARY KEY(principal_id,role)
);
CREATE TABLE app.preference (
 principal_id uuid PRIMARY KEY REFERENCES app.principal,
 invite_verify boolean NOT NULL DEFAULT true, allow_explain boolean NOT NULL DEFAULT false,
 contribute_context boolean NOT NULL DEFAULT false, concise boolean NOT NULL DEFAULT false,
 remember_presentation boolean NOT NULL DEFAULT false,
 revision integer NOT NULL DEFAULT 0 CHECK(revision>=0)
);
CREATE TABLE app.source (
 id uuid PRIMARY KEY, uri text NOT NULL UNIQUE, license text NOT NULL,
 content_hash app.sha256, reviewed_at timestamptz, expires_at timestamptz,
 state text NOT NULL CHECK(state IN ('PENDING','APPROVED','REJECTED','REVOKED')),
 revision integer NOT NULL DEFAULT 0 CHECK(revision>=0)
);
CREATE TABLE app.collection_job (
 id uuid PRIMARY KEY, source_id uuid NOT NULL REFERENCES app.source,
 schedule text, enabled boolean NOT NULL DEFAULT false,
 state text NOT NULL CHECK(state IN ('QUEUED','RUNNING','COMPLETE','FAILED','STOPPED')),
 next_run_at timestamptz, last_run_at timestamptz, content_hash app.sha256,
 reason_code text, revision integer NOT NULL DEFAULT 0 CHECK(revision>=0)
);
CREATE TABLE app.deletion_job (
 id uuid PRIMARY KEY, owner_id uuid NOT NULL REFERENCES app.principal,
 state text NOT NULL CHECK(state IN ('QUEUED','RUNNING','COMPLETE','FAILED')),
 pending_count integer NOT NULL CHECK(pending_count>=0),
 cutoff_at timestamptz NOT NULL, created_at timestamptz NOT NULL DEFAULT now(), finished_at timestamptz
);
CREATE TABLE app.model_bundle (
 id text PRIMARY KEY, mode text NOT NULL CHECK(mode IN ('B1','B2','B3','B4','B5')),
 feature_schema text NOT NULL, extractor text NOT NULL, calibration text NOT NULL,
 artifact_uri text NOT NULL, artifact_hash app.sha256 NOT NULL,
 state text NOT NULL CHECK(state IN ('DRAFT','APPROVED','REVOKED')),
 metrics jsonb NOT NULL DEFAULT '{}'
);
CREATE TABLE app.knowledge_release (
 id text PRIMARY KEY, question_version text NOT NULL,
 content_hash app.sha256 NOT NULL, state text NOT NULL CHECK(state IN ('DRAFT','APPROVED','PUBLISHED','REVOKED')),
 author_id uuid NOT NULL REFERENCES app.principal, reviewer_id uuid REFERENCES app.principal,
 valid_until timestamptz NOT NULL, CHECK (author_id IS DISTINCT FROM reviewer_id),
 CHECK (state NOT IN ('APPROVED','PUBLISHED') OR reviewer_id IS NOT NULL)
);
CREATE TABLE app.knowledge_item (
 release_id text REFERENCES app.knowledge_release, id text NOT NULL,
 source_uri text NOT NULL, source_hash app.sha256 NOT NULL,
 reviewed_at timestamptz NOT NULL, expires_at timestamptz NOT NULL,
 guide text NOT NULL, revoked_at timestamptz, PRIMARY KEY(release_id,id),
 CHECK(expires_at>reviewed_at)
);
CREATE TABLE app.question (
 release_id text REFERENCES app.knowledge_release, id text NOT NULL,
 context_code text NOT NULL CHECK(context_code ~ '^CTX_R0[1-7]$'),
 prompt text NOT NULL, why text NOT NULL,
 weight app.probability NOT NULL, PRIMARY KEY(release_id,id), UNIQUE(release_id,context_code)
);
CREATE TABLE app.deployment (
 scope text PRIMARY KEY CHECK(scope IN ('MODEL_B1','MODEL_B3','KNOWLEDGE')),
 bundle_id text REFERENCES app.model_bundle, release_id text REFERENCES app.knowledge_release,
 revision integer NOT NULL DEFAULT 0 CHECK(revision>=0),
 CHECK((scope='KNOWLEDGE' AND release_id IS NOT NULL AND bundle_id IS NULL)
 OR (scope<>'KNOWLEDGE' AND bundle_id IS NOT NULL AND release_id IS NULL))
);
CREATE TABLE app.snapshot (
 id uuid PRIMARY KEY, owner_id uuid NOT NULL REFERENCES app.principal,
 display_url text NOT NULL, hostname text NOT NULL,
 input_hash app.sha256 NOT NULL, html_hash app.sha256, object_uri text,
 captured_at timestamptz NOT NULL, expires_at timestamptz NOT NULL,
 coverage jsonb NOT NULL, parser_version text NOT NULL,
 UNIQUE(id,owner_id), CHECK(expires_at>captured_at)
);
-- Assessment exists only after successful scoring; failures live in trace_event.
CREATE TABLE app.assessment (
 id uuid PRIMARY KEY, owner_id uuid NOT NULL REFERENCES app.principal,
 snapshot_id uuid NOT NULL, trace_id uuid NOT NULL UNIQUE,
 bundle_id text NOT NULL REFERENCES app.model_bundle,
 release_id text NOT NULL REFERENCES app.knowledge_release,
 policy_version text NOT NULL, p1 app.probability NOT NULL,
 mode text NOT NULL CHECK(mode IN ('B1','B3','B4')),
 route text NOT NULL CHECK(route IN ('SKIP','VERIFY','EXPLAIN_ONLY')),
 turn_limit integer NOT NULL CHECK(turn_limit BETWEEN 0 AND 3),
 created_at timestamptz NOT NULL DEFAULT now(),
 FOREIGN KEY(snapshot_id,owner_id) REFERENCES app.snapshot(id,owner_id),
 UNIQUE(id,snapshot_id), UNIQUE(id,owner_id), UNIQUE(id,release_id)
);
CREATE FUNCTION app.block_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'immutable record: %', TG_TABLE_NAME; END $$;
CREATE TRIGGER immutable_assessment BEFORE UPDATE ON app.assessment
 FOR EACH ROW EXECUTE FUNCTION app.block_mutation();
CREATE TABLE app.evidence (
 assessment_id uuid NOT NULL, snapshot_id uuid NOT NULL, id text NOT NULL,
 source text NOT NULL CHECK(source IN ('URL','HTML','METADATA','OCR','PDF')),
 locator text NOT NULL, excerpt_redacted text NOT NULL, source_hash app.sha256 NOT NULL,
 PRIMARY KEY(assessment_id,id),
 FOREIGN KEY(assessment_id,snapshot_id) REFERENCES app.assessment(id,snapshot_id) ON DELETE CASCADE
);
CREATE TABLE app.predicted_label (
 assessment_id uuid REFERENCES app.assessment ON DELETE CASCADE,
 label text CHECK(label ~ '^T0[1-7]$'),
 value text NOT NULL CHECK(value IN ('YES','NO','UNKNOWN','ABSTAIN')),
 score app.probability, threshold app.probability, taxonomy text NOT NULL,
 PRIMARY KEY(assessment_id,label), CHECK(value<>'ABSTAIN' OR score IS NULL)
);
CREATE TABLE app.verification_session (
 id uuid PRIMARY KEY, assessment_id uuid NOT NULL UNIQUE,
 owner_id uuid NOT NULL, release_id text NOT NULL,
 revision integer NOT NULL DEFAULT 0 CHECK(revision>=0),
 state text NOT NULL CHECK(state IN ('ACTIVE','COMPLETED','EARLY_STOPPED','EXPIRED')),
 turn_count integer NOT NULL DEFAULT 0 CHECK(turn_count BETWEEN 0 AND 3),
 p2_shadow app.probability, stop_reason text, expires_at timestamptz NOT NULL,
 FOREIGN KEY(assessment_id,owner_id) REFERENCES app.assessment(id,owner_id) ON DELETE CASCADE,
 FOREIGN KEY(assessment_id,release_id) REFERENCES app.assessment(id,release_id),
 UNIQUE(id,release_id)
);
-- Append a revision on edit, never overwrite a confirmed fact. Latest revision wins.
CREATE TABLE app.answer_revision (
 session_id uuid NOT NULL, release_id text NOT NULL, question_id text NOT NULL,
 revision integer NOT NULL CHECK(revision>0),
 answer text NOT NULL CHECK(answer IN ('YES','NO','UNKNOWN')),
 origin text NOT NULL DEFAULT 'SELF_DECLARED' CHECK(origin='SELF_DECLARED'),
 is_new_event boolean NOT NULL DEFAULT false,
 confirmed_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(session_id,question_id,revision),
 FOREIGN KEY(session_id,release_id) REFERENCES app.verification_session(id,release_id) ON DELETE CASCADE,
 FOREIGN KEY(release_id,question_id) REFERENCES app.question(release_id,id)
);
CREATE TABLE app.llm_reservation (
 -- Deliberately no cascading FK: deletion must not reset the consumed budget.
 assessment_id uuid PRIMARY KEY, owner_hash app.sha256 NOT NULL,
 purpose text NOT NULL DEFAULT 'EXPLAIN' CHECK(purpose='EXPLAIN'),
 status text NOT NULL CHECK(status IN ('RESERVED','SENT','SUCCESS','TIMEOUT','ERROR','CANCELLED')),
 prompt_version text NOT NULL, model_version text NOT NULL,
 sent_count integer NOT NULL DEFAULT 0 CHECK(sent_count BETWEEN 0 AND 1),
 tokens integer CHECK(tokens>=0), cost numeric CHECK(cost>=0),
 reserved_at timestamptz NOT NULL DEFAULT now(), sent_at timestamptz,
 CHECK((sent_count=0 AND sent_at IS NULL) OR (sent_count=1 AND sent_at IS NOT NULL))
);
CREATE TABLE app.advice (
 assessment_id uuid PRIMARY KEY REFERENCES app.assessment ON DELETE CASCADE,
 context_revision integer NOT NULL CHECK(context_revision>=0),
 release_id text NOT NULL REFERENCES app.knowledge_release,
 template_id text, body_redacted text NOT NULL, citations jsonb NOT NULL,
 fallback_reason text, created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE app.feedback (
 id uuid PRIMARY KEY, assessment_id uuid REFERENCES app.assessment ON DELETE SET NULL,
 owner_id uuid REFERENCES app.principal, target text NOT NULL,
 kind text NOT NULL CHECK(kind IN ('FALSE_POSITIVE','MISSED_SIGN','UNCLEAR','IRRELEVANT_QUESTION','UNHELPFUL')),
 state text NOT NULL DEFAULT 'PENDING' CHECK(state IN ('PENDING','REVIEWED','REJECTED')),
 created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE app.idempotency (
 owner_id uuid REFERENCES app.principal, operation text NOT NULL, key text NOT NULL CHECK(length(key) BETWEEN 1 AND 200),
 payload_hash app.sha256 NOT NULL, resource_id uuid,
 status text NOT NULL CHECK(status IN ('PENDING','COMPLETE','FAILED','DELETED')),
 expires_at timestamptz NOT NULL, PRIMARY KEY(owner_id,operation,key)
);
CREATE TABLE app.context_card (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 scope text NOT NULL, positive_codes text[] NOT NULL,
 signature app.sha256 NOT NULL UNIQUE, guide_release text NOT NULL, guide_id text NOT NULL,
 support_count integer NOT NULL CHECK(support_count>0),
 state text NOT NULL CHECK(state IN ('PENDING','APPROVED','REJECTED','PUBLISHED','REVOKED')),
 author_id uuid NOT NULL REFERENCES app.principal, reviewer_id uuid REFERENCES app.principal,
 reason text, expires_at timestamptz NOT NULL,
 FOREIGN KEY(guide_release,guide_id) REFERENCES app.knowledge_item(release_id,id),
 CHECK(author_id IS DISTINCT FROM reviewer_id),
 CHECK(positive_codes <@ ARRAY['CTX_R01','CTX_R02','CTX_R03','CTX_R04','CTX_R05','CTX_R06','CTX_R07']::text[]),
 CHECK(cardinality(positive_codes)>0),
 CHECK(state NOT IN ('APPROVED','PUBLISHED') OR reviewer_id IS NOT NULL),
 CHECK(state<>'PUBLISHED' OR support_count>=5)
);
CREATE TABLE app.trace_event (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, trace_id uuid NOT NULL,
 assessment_id uuid, stage text NOT NULL, reason_code text NOT NULL,
 duration_ms integer CHECK(duration_ms>=0), data_redacted jsonb NOT NULL DEFAULT '{}',
 created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE app.audit_event (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, actor_id uuid REFERENCES app.principal,
 action text NOT NULL, resource text NOT NULL, reason text NOT NULL,
 before_version text, after_version text, created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TRIGGER immutable_audit BEFORE UPDATE OR DELETE ON app.audit_event
 FOR EACH ROW EXECUTE FUNCTION app.block_mutation();
CREATE INDEX assessment_owner_time ON app.assessment(owner_id,created_at DESC,id);
CREATE INDEX trace_lookup ON app.trace_event(trace_id,created_at);
CREATE INDEX feedback_pending ON app.feedback(state,created_at);
CREATE INDEX card_lookup ON app.context_card(scope,state,expires_at);
CREATE INDEX session_expiry ON app.verification_session(expires_at) WHERE state='ACTIVE';

-- Offline dataset registry: no FK to private production answers or assessments.
CREATE TABLE research.dataset_source (
 id text PRIMARY KEY, uri text NOT NULL, revision text NOT NULL,
 license text NOT NULL, license_status text NOT NULL CHECK(license_status IN ('PENDING','APPROVED','REJECTED')),
 checksum app.sha256 NOT NULL, received_at timestamptz NOT NULL, delete_after timestamptz,
 UNIQUE(uri,revision)
);
CREATE TABLE research.sample (
 id text PRIMARY KEY, source_id text NOT NULL REFERENCES research.dataset_source,
 source_record_id text NOT NULL, captured_at timestamptz NOT NULL,
 url_redacted text NOT NULL, html_fixture text, object_uri text,
 content_hash app.sha256 NOT NULL, domain_group text NOT NULL, content_cluster text NOT NULL,
 lang text NOT NULL, coverage text NOT NULL CHECK(coverage IN ('URL_ONLY','FULL','DEGRADED')),
 binary_label text NOT NULL CHECK(binary_label IN ('PHISHING','BENIGN','UNKNOWN')),
 synthetic boolean NOT NULL DEFAULT false, UNIQUE(source_id,source_record_id)
);
CREATE TABLE research.annotation (
 sample_id text REFERENCES research.sample, taxonomy text NOT NULL,
 label text CHECK(label ~ '^T0[1-7]$'), reviewer text NOT NULL,
 value text NOT NULL CHECK(value IN ('YES','NO','UNKNOWN')),
 evidence jsonb NOT NULL, round integer NOT NULL CHECK(round>0),
 adjudicated boolean NOT NULL DEFAULT false,
 PRIMARY KEY(sample_id,taxonomy,label,reviewer,round)
);
CREATE TABLE research.split_version (
 id text PRIMARY KEY, seed integer NOT NULL, algorithm text NOT NULL,
 psl_version text NOT NULL, manifest_hash app.sha256 NOT NULL, frozen boolean NOT NULL DEFAULT false
);
CREATE TABLE research.split_group (
 version_id text REFERENCES research.split_version, group_id text NOT NULL,
 split text NOT NULL CHECK(split IN ('TRAIN','CALIBRATION','VALIDATION','TEST','AUTHOR_TEST','CHALLENGE')),
 PRIMARY KEY(version_id,group_id)
);
CREATE TABLE research.split_member (
 version_id text NOT NULL, group_id text NOT NULL, sample_id text REFERENCES research.sample,
 PRIMARY KEY(version_id,sample_id),
 FOREIGN KEY(version_id,group_id) REFERENCES research.split_group(version_id,group_id)
);
CREATE TABLE research.training_run (
 id text PRIMARY KEY, split_version text NOT NULL REFERENCES research.split_version,
 code_ref text NOT NULL, seed integer NOT NULL, feature_schema text NOT NULL,
 extractor text NOT NULL, config jsonb NOT NULL, metrics jsonb NOT NULL,
 artifact_hash app.sha256, state text NOT NULL CHECK(state IN ('PLANNED','RUNNING','FAILED','COMPLETE'))
);
CREATE TABLE research.scenario (
 id text PRIMARY KEY, sample_id text NOT NULL REFERENCES research.sample,
 purpose text NOT NULL, p1_fixture app.probability,
 expected_route text NOT NULL CHECK(expected_route IN ('SKIP','VERIFY','EXPLAIN_ONLY','FAIL_CLOSED','CONTEXT_ONLY')),
 expected_turn_limit integer NOT NULL CHECK(expected_turn_limit BETWEEN 0 AND 3),
 answers jsonb NOT NULL DEFAULT '[]', expected_p2 app.probability,
 expected jsonb NOT NULL, hax_ids integer[] NOT NULL,
 CHECK(hax_ids <@ ARRAY[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18])
);
COMMIT;
