-- Apply once after schema 002. This extension only handles explicit self-declarations.
BEGIN;
CREATE TABLE app.context_code(
 release_id text REFERENCES app.knowledge_release, topic text CHECK(topic ~ '^[A-Z_]{2,24}$'),
 code text CHECK(code ~ '^[A-Z_]{2,32}$'), slot smallint NOT NULL CHECK(slot BETWEEN 0 AND 7),
 item_id text NOT NULL, PRIMARY KEY(release_id,topic,code),
 FOREIGN KEY(release_id,item_id) REFERENCES app.knowledge_item(release_id,id),
 UNIQUE(release_id,topic,code,slot)
);
CREATE TABLE app.context_proposal(
 session_id uuid PRIMARY KEY, release_id text NOT NULL, base_revision integer NOT NULL,
 proposal_id uuid NOT NULL UNIQUE, topic text NOT NULL, object_key text NOT NULL CHECK(object_key IN ('A','B','C')),
 slot smallint NOT NULL, code text NOT NULL, retract boolean NOT NULL, expires_at timestamptz NOT NULL,
 FOREIGN KEY(session_id,release_id) REFERENCES app.verification_session(id,release_id) ON DELETE CASCADE,
 FOREIGN KEY(release_id,topic,code,slot) REFERENCES app.context_code(release_id,topic,code,slot)
);
CREATE TABLE app.context_event(
 event_id uuid PRIMARY KEY, session_id uuid NOT NULL, release_id text NOT NULL,
 revision integer NOT NULL CHECK(revision>0), topic text NOT NULL, object_key text NOT NULL CHECK(object_key IN ('A','B','C')),
 slot smallint NOT NULL, code text, previous_id uuid UNIQUE,
 origin text NOT NULL DEFAULT 'SELF_DECLARED' CHECK(origin='SELF_DECLARED'),
 op text NOT NULL CHECK(op IN ('SET','REPLACE','RETRACT')),
 confirmed_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 UNIQUE(session_id,revision), UNIQUE(session_id,topic,object_key,slot,event_id),
 CHECK((op='RETRACT')=(code IS NULL)), CHECK(op='SET' OR previous_id IS NOT NULL),
 FOREIGN KEY(session_id,topic,object_key,slot,previous_id)
 REFERENCES app.context_event(session_id,topic,object_key,slot,event_id),
 FOREIGN KEY(session_id,release_id) REFERENCES app.verification_session(id,release_id) ON DELETE CASCADE,
 FOREIGN KEY(release_id,topic,code,slot) REFERENCES app.context_code(release_id,topic,code,slot)
);
CREATE TRIGGER immutable_context BEFORE UPDATE ON app.context_event
 FOR EACH ROW EXECUTE FUNCTION app.block_mutation();
CREATE TABLE app.context_head(
 session_id uuid, topic text, object_key text, slot smallint, event_id uuid NOT NULL UNIQUE,
 PRIMARY KEY(session_id,topic,object_key,slot),
 FOREIGN KEY(session_id,topic,object_key,slot,event_id)
 REFERENCES app.context_event(session_id,topic,object_key,slot,event_id) ON DELETE CASCADE
);
CREATE TABLE app.context_receipt(
 session_id uuid REFERENCES app.verification_session ON DELETE CASCADE,
 request_id uuid, proposal_id uuid NOT NULL, base_revision integer NOT NULL,
 revision integer NOT NULL, PRIMARY KEY(session_id,request_id), UNIQUE(session_id,proposal_id)
);
CREATE TABLE app.context_outbox(
 event_id uuid PRIMARY KEY, session_id uuid REFERENCES app.verification_session ON DELETE CASCADE,
 revision integer NOT NULL, kind text NOT NULL CHECK(kind IN ('INVALIDATE','PURGE')),
 delivered_at timestamptz, UNIQUE(session_id,revision)
);
CREATE INDEX context_pending ON app.context_outbox(session_id,revision) WHERE delivered_at IS NULL;
CREATE INDEX context_expiry ON app.context_proposal(expires_at);
CREATE TABLE app.context_trace(
 trace_id uuid PRIMARY KEY, recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 operation text NOT NULL CHECK(operation IN ('READ','PROPOSE','CONFIRM','DELETE')),
 status integer NOT NULL, duration_ms integer NOT NULL CHECK(duration_ms>=0),
 route text NOT NULL CHECK(route='LOCAL_ONLY'), reservations_before integer, reservations_after integer
);
COMMIT;
