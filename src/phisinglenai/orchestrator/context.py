"""Serialized, one-field supplements. No invocation path to an LLM or ML scorer."""
from time import perf_counter
from uuid import uuid4

from fastapi import HTTPException
from psycopg.rows import dict_row


def require(value, status=409):
    if not value:
        raise HTTPException(status, {404: "unavailable", 409: "refresh_required",
                                     422: "unsupported_option"}[status])
    return value


def budget(cur, assessment):
    # No reservation and an unsent reservation both have zero sends, but differ for LOCAL_ONLY.
    return cur.execute("""
        SELECT reserved_at, status, sent_count FROM app.llm_reservation WHERE assessment_id=%s
        """, (assessment,)).fetchone()


def current(cur, state, sid, topic, obj, slot):
    existing = cur.execute("""
        SELECT e.event_id,e.code FROM app.context_head h JOIN app.context_event e USING(event_id)
        WHERE h.session_id=%s AND h.topic=%s AND h.object_key=%s AND h.slot=%s
        """, (sid, topic, obj, slot)).fetchone()
    if existing and existing["code"]:
        # The old code is part of the preview and the transition being confirmed.
        require(allowed(cur, state, topic, existing["code"]) == slot, 422)
    return existing


def allowed(cur, state, topic, code):
    item = require(cur.execute("""
        SELECT c.slot,k.expires_at FROM app.context_code c JOIN app.knowledge_item k
        ON k.release_id=c.release_id AND k.id=c.item_id
        WHERE c.release_id=%s AND c.topic=%s AND c.code=%s
          AND k.revoked_at IS NULL AND k.expires_at>clock_timestamp()
          AND k.reviewed_at<=clock_timestamp() FOR SHARE OF k,c
        """, (state["release_id"], topic, code)).fetchone(), 422)
    if state.get("check_sources"):
        live = require(cur.execute("""
            SELECT i.valid_until FROM app.context_code c JOIN app.live_item i
            ON i.release_id=c.release_id AND i.id=c.item_id
            WHERE c.release_id=%s AND c.topic=%s AND c.code=%s
        """, (state["release_id"], topic, code)).fetchone(), 422)
        item["expires_at"] = min(item["expires_at"], live["valid_until"])
    state["item_expiry"] = min(item["expires_at"], state.get("item_expiry", item["expires_at"]))
    return item["slot"]


def check_deadlines(cur, state):
    # Share/update locks protect the rows, but time can advance while waiting for a write.
    now = cur.execute("SELECT clock_timestamp() AS checked_at").fetchone()["checked_at"]
    require(now < min(state["expires_at"], state["release_expiry"]), 404)
    if "item_expiry" in state:
        require(now < state["item_expiry"], 422)
    if "proposal_expiry" in state:
        require(now < state["proposal_expiry"])


def apply(cur, op, sid, state, body, *, proposal_id=None, durable=False):
    rev, release = state["revision"], state["release_id"]
    if op == "READ":
        rows = cur.execute("""
            SELECT e.topic,e.object_key,e.code FROM app.context_head h
            JOIN app.context_event e USING(event_id)
            WHERE h.session_id=%s AND e.code IS NOT NULL ORDER BY e.topic,e.object_key,e.slot
            """, (sid,)).fetchall()
        for row in rows:
            allowed(cur, state, row["topic"], row["code"])
        return {"revision": rev, "release": release, "facts": rows}
    if op == "CONFIRM":
        receipt = cur.execute("""
            SELECT * FROM app.context_receipt WHERE session_id=%s AND request_id=%s
            """, (sid, body.request_id)).fetchone()
        if receipt:
            require(receipt["proposal_id"] == body.proposal_id and receipt["base_revision"] == body.revision)
            return {"revision": receipt["revision"], "replayed": True}
    require(body.revision == rev)
    if op == "PROPOSE":
        slot = allowed(cur, state, body.topic, body.code)
        existing = current(cur, state, sid, body.topic, body.object_key, slot)
        unchanged = existing and existing["code"] == body.code
        require(unchanged if body.retract else not unchanged)
        objects = cur.execute("""
            SELECT DISTINCT h.topic,h.object_key FROM app.context_head h
            JOIN app.context_event e USING(event_id)
            WHERE h.session_id=%s AND e.code IS NOT NULL
            """, (sid,)).fetchall()
        require(len(objects) < 8 or any(x["topic"] == body.topic and x["object_key"] == body.object_key
                                        for x in objects))
        token = proposal_id or uuid4()
        cur.execute("DELETE FROM app.context_proposal WHERE session_id=%s", (sid,))
        state["proposal_expiry"] = cur.execute("""
            INSERT INTO app.context_proposal VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,
            LEAST(%s,clock_timestamp()+interval '10 minutes')) RETURNING expires_at
            """, (sid, release, rev, token, body.topic, body.object_key, slot,
                  body.code, body.retract, state["expires_at"])).fetchone()["expires_at"]
        return {"proposal_id": token, "revision": rev, "replaces": existing and existing["code"]}
    event = uuid4()
    if op == "DELETE":
        require(not cur.execute("SELECT 1 FROM app.context_outbox WHERE session_id=%s AND kind='PURGE'",
                                (sid,)).fetchone())
        cur.execute("DELETE FROM app.context_proposal WHERE session_id=%s", (sid,))
        cur.execute("DELETE FROM app.context_receipt WHERE session_id=%s", (sid,))
        cur.execute("DELETE FROM app.context_event WHERE session_id=%s", (sid,))
        if not durable:  # Standalone P0 schema, before the independent M7 log.
            cur.execute("DELETE FROM app.context_outbox WHERE session_id=%s", (sid,))
        cur.execute("""UPDATE app.verification_session SET state='EXPIRED', revision=revision+1
                       WHERE id=%s""", (sid,))
        kind = "PURGE"
    else:
        require(op == "CONFIRM")
        p = require(cur.execute("""
            SELECT * FROM app.context_proposal WHERE session_id=%s AND proposal_id=%s
            AND base_revision=%s AND expires_at>clock_timestamp() FOR UPDATE
            """, (sid, body.proposal_id, rev)).fetchone())
        state["proposal_expiry"] = p["expires_at"]
        topic, obj, code = p["topic"], p["object_key"], p["code"]
        slot = allowed(cur, state, topic, code)
        require(slot == p["slot"])
        old = current(cur, state, sid, topic, obj, slot)
        if p["retract"]:
            require(old and old["code"] == code)
        change = "RETRACT" if p["retract"] else ("REPLACE" if old and old["code"] else "SET")
        cur.execute("""
            INSERT INTO app.context_event(event_id,session_id,release_id,revision,topic,object_key,
                slot,code,previous_id,op) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (event, sid, release, rev+1, topic, obj, slot, None if p["retract"] else code,
                  old and old["event_id"], change))
        cur.execute("""INSERT INTO app.context_head VALUES (%s,%s,%s,%s,%s)
                       ON CONFLICT(session_id,topic,object_key,slot)
                       DO UPDATE SET event_id=excluded.event_id""", (sid, topic, obj, slot, event))
        cur.execute("INSERT INTO app.context_receipt VALUES (%s,%s,%s,%s,%s)",
                    (sid, body.request_id, body.proposal_id, rev, rev+1))
        require(cur.execute("""DELETE FROM app.context_proposal WHERE session_id=%s
                               AND expires_at>clock_timestamp()""", (sid,)).rowcount == 1)
        require(cur.execute("""UPDATE app.verification_session SET revision=revision+1
                               WHERE id=%s AND revision=%s AND expires_at>clock_timestamp()""",
                            (sid, rev)).rowcount == 1)
        kind = "INVALIDATE"
    cur.execute("""INSERT INTO app.context_outbox(event_id,session_id,revision,kind)
                   VALUES (%s,%s,%s,%s)""", (event, sid, rev+1, kind))
    return {"revision": rev+1, "replayed": False}


def run(db, operation, assessment, session, owner, body, trace_id, start):
    with db.transaction(), db.cursor(row_factory=dict_row) as cur:
        cur.execute("SET LOCAL lock_timeout = '1s'")
        cur.execute("SET LOCAL statement_timeout = '3s'")
        state = require(cur.execute("""
            SELECT s.revision,s.release_id,s.expires_at FROM app.verification_session s
            JOIN app.principal u ON u.id=s.owner_id
            JOIN app.role_grant g ON g.principal_id=u.id AND g.role='USER'
            JOIN app.assessment a ON a.id=s.assessment_id AND a.owner_id=u.id
            WHERE s.id=%s AND s.assessment_id=%s AND s.owner_id=%s AND u.state='ACTIVE'
              AND (s.state='ACTIVE' OR (%s AND NOT EXISTS (
                  SELECT 1 FROM app.context_outbox o WHERE o.session_id=s.id AND o.kind='PURGE')))
            FOR UPDATE OF s FOR SHARE OF u,g,a
            """, (session, assessment, owner, operation == "DELETE")).fetchone(), 404)
        if operation != "DELETE":
            state["release_expiry"] = require(cur.execute("""
                SELECT valid_until FROM app.knowledge_release WHERE id=%s AND state='PUBLISHED'
                AND valid_until>clock_timestamp() AND %s>clock_timestamp() FOR SHARE
                """, (state["release_id"], state["expires_at"])).fetchone(), 404)["valid_until"]
        before = budget(cur, assessment)
        result = apply(cur, operation, session, state, body)
        audit(cur, assessment, operation, trace_id, start, before)
        if operation != "DELETE":
            check_deadlines(cur, state)
        return result


def audit(cur, assessment, operation, trace_id, start, before, *, status=None):
    after = budget(cur, assessment)
    require(before == after)
    cur.execute("""
        INSERT INTO app.context_trace(trace_id,operation,status,duration_ms,route,
            reservations_before,reservations_after) VALUES (%s,%s,%s,%s,'LOCAL_ONLY',%s,%s)
        """, (trace_id, operation, status or (201 if operation == "PROPOSE" else 200),
              round(1000*(perf_counter()-start)),
              before["sent_count"] if before else 0, after["sent_count"] if after else 0))
