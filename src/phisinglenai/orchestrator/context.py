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
    row = cur.execute("SELECT sent_count FROM app.llm_reservation WHERE assessment_id=%s",
                      (assessment,)).fetchone()
    return row["sent_count"] if row else 0


def current(cur, sid, topic, obj, slot):
    return cur.execute("""
        SELECT e.event_id,e.code FROM app.context_head h JOIN app.context_event e USING(event_id)
        WHERE h.session_id=%s AND h.topic=%s AND h.object_key=%s AND h.slot=%s
        """, (sid, topic, obj, slot)).fetchone()


def allowed(cur, release, topic, code):
    return require(cur.execute("""
        SELECT c.slot FROM app.context_code c JOIN app.knowledge_item k
        ON k.release_id=c.release_id AND k.id=c.item_id
        WHERE c.release_id=%s AND c.topic=%s AND c.code=%s
          AND k.revoked_at IS NULL AND k.expires_at>clock_timestamp()
          AND k.reviewed_at<=clock_timestamp() FOR SHARE OF k,c
        """, (release, topic, code)).fetchone(), 422)["slot"]


def apply(cur, op, sid, state, body):
    rev, release = state["revision"], state["release_id"]
    if op == "READ":
        rows = cur.execute("""
            SELECT e.topic,e.object_key,e.code FROM app.context_head h
            JOIN app.context_event e USING(event_id)
            WHERE h.session_id=%s AND e.code IS NOT NULL ORDER BY e.topic,e.object_key,e.slot
            """, (sid,)).fetchall()
        for row in rows:
            allowed(cur, release, row["topic"], row["code"])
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
        slot = allowed(cur, release, body.topic, body.code)
        existing = current(cur, sid, body.topic, body.object_key, slot)
        unchanged = existing and existing["code"] == body.code
        require(unchanged if body.retract else not unchanged)
        objects = cur.execute("""
            SELECT DISTINCT h.topic,h.object_key FROM app.context_head h
            JOIN app.context_event e USING(event_id)
            WHERE h.session_id=%s AND e.code IS NOT NULL
            """, (sid,)).fetchall()
        require(len(objects) < 8 or any(x["topic"] == body.topic and x["object_key"] == body.object_key
                                        for x in objects))
        token = uuid4()
        cur.execute("DELETE FROM app.context_proposal WHERE session_id=%s", (sid,))
        cur.execute("""
            INSERT INTO app.context_proposal VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,
            LEAST(%s,clock_timestamp()+interval '10 minutes'))
            """, (sid, release, rev, token, body.topic, body.object_key, slot,
                  body.code, body.retract, state["expires_at"]))
        return {"proposal_id": token, "revision": rev, "replaces": existing and existing["code"]}
    event = uuid4()
    if op == "DELETE":
        require(not cur.execute("SELECT 1 FROM app.context_outbox WHERE session_id=%s AND kind='PURGE'",
                                (sid,)).fetchone())
        cur.execute("DELETE FROM app.context_proposal WHERE session_id=%s", (sid,))
        cur.execute("DELETE FROM app.context_receipt WHERE session_id=%s", (sid,))
        cur.execute("DELETE FROM app.context_event WHERE session_id=%s", (sid,))
        cur.execute("DELETE FROM app.context_outbox WHERE session_id=%s", (sid,))
        cur.execute("""UPDATE app.verification_session SET state='EXPIRED', revision=revision+1
                       WHERE id=%s""", (sid,))
        kind = "PURGE"
    else:
        require(op == "CONFIRM")
        p = require(cur.execute("""
            SELECT * FROM app.context_proposal WHERE session_id=%s AND proposal_id=%s
            AND base_revision=%s AND expires_at>clock_timestamp()
            """, (sid, body.proposal_id, rev)).fetchone())
        topic, obj, code = p["topic"], p["object_key"], p["code"]
        slot = allowed(cur, release, topic, code)
        require(slot == p["slot"])
        old = current(cur, sid, topic, obj, slot)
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
            require(cur.execute("""
                SELECT 1 FROM app.knowledge_release WHERE id=%s AND state='PUBLISHED'
                AND valid_until>clock_timestamp() AND %s>clock_timestamp() FOR SHARE
                """, (state["release_id"], state["expires_at"])).fetchone(), 404)
        before = budget(cur, assessment)
        result = apply(cur, operation, session, state, body)
        after = budget(cur, assessment)
        require(before == after)
        cur.execute("""
            INSERT INTO app.context_trace(trace_id,operation,status,duration_ms,route,
                reservations_before,reservations_after) VALUES (%s,%s,%s,%s,'LOCAL_ONLY',%s,%s)
            """, (trace_id, operation, 201 if operation == "PROPOSE" else 200,
                  round(1000*(perf_counter()-start)), before, after))
        return result
