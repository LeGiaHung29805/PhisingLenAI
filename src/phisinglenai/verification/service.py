"""One lock order, one revision and one turn budget for structured answers and P0."""
from time import perf_counter
from types import SimpleNamespace
from uuid import uuid4

import psycopg
from fastapi import HTTPException
from psycopg.rows import dict_row

from phisinglenai.agents import advice
from phisinglenai.agents.provider import Outcome, delivery_observer
from phisinglenai.agents.selection import prioritize
from phisinglenai.api.errors import Failure
from phisinglenai.orchestrator import context
from phisinglenai.persistence.history import missing

from .choices import options, validate_option
from .guidance import guidance
from .safety import contextual
from .policy import Fact, WEIGHTS, latest, select_question, shadow
from .transaction import receipt, transaction


def _lock(cur, owner, assessment=None, session=None, *, start=False):
    if assessment is None:
        row = cur.execute("""
            SELECT assessment_id FROM app.verification_session WHERE id=%s AND owner_id=%s
        """, (session, owner)).fetchone()
        if not row:
            missing(cur, owner, session=session)
        assessment = row["assessment_id"]
    lock = " FOR UPDATE OF a" if start else " FOR SHARE OF a"
    parent = cur.execute("""
        SELECT a.id AS assessment_id,a.owner_id,a.trace_id,a.release_id,a.p1,a.turn_limit,
               a.route,a.snapshot_id,a.policy_version,m.versions->>'questions' AS version,m.kb_hash,
               m.explain_model,m.explain_generation,m.selector,
               a.created_at<=clock_timestamp()-interval '30 days' AS retired
        FROM app.assessment a LEFT JOIN app.assessment_manifest m ON m.assessment_id=a.id
        WHERE a.id=%s AND a.owner_id=%s
    """ + lock, (assessment, owner)).fetchone()
    if not parent:
        missing(cur, owner, assessment)
    if parent["retired"]:
        raise Failure(410)
    state = cur.execute("""
        SELECT id,state,revision,turn_count,shown,pending_question_id,pending_turn_id,
               stop_reason,expires_at,expires_at<=clock_timestamp() AS elapsed
        FROM app.verification_session WHERE assessment_id=%s AND owner_id=%s FOR UPDATE
    """, (assessment, owner)).fetchone()
    if session and (not state or state["id"] != session):
        raise Failure(404)
    return {**parent, **(state or {})}


def _available(cur, s):
    # Do not follow the current deployment if it has changed since Gate 1.
    s["epoch"] = cur.execute("SELECT epoch FROM app.knowledge_control FOR SHARE").fetchone()["epoch"]
    s["check_sources"] = True
    source = cur.execute("""
        SELECT l.valid_until,i.expires_at,l.published_at FROM app.knowledge_release r
        JOIN app.live_knowledge l ON l.id=r.id
        JOIN app.knowledge_item i ON i.release_id=r.id
        JOIN app.live_item checked ON (checked.release_id,checked.id)=(i.release_id,i.id)
        WHERE r.id=%s AND r.question_version=%s AND r.content_hash=%s
          AND r.state='PUBLISHED' AND r.valid_until>clock_timestamp()
          AND i.reviewed_at<=clock_timestamp() AND i.revoked_at IS NULL
          AND i.expires_at>clock_timestamp()
        ORDER BY i.expires_at DESC,i.id LIMIT 1 FOR SHARE OF r,i
    """, (s["release_id"], s["version"], s["kb_hash"])).fetchone()
    if not source:
        return False
    s["managed"] = source["published_at"] is not None
    s["release_expiry"] = min(source["valid_until"], source["expires_at"])
    return True


def _questions(cur, s):
    return cur.execute("""
        SELECT id,context_code,prompt,why,separate_event,weight FROM app.question
        WHERE release_id=%s AND btrim(id)<>'' AND btrim(prompt)<>'' AND btrim(why)<>''
        ORDER BY priority,context_code FOR SHARE
    """, (s["release_id"],)).fetchall()


def _answers(cur, sid):
    return cur.execute("""
        SELECT DISTINCT ON (a.question_id) a.question_id,a.turn_id,a.answer,a.option_code,a.revision,
               a.is_new_event,q.context_code,q.prompt
        FROM app.answer_revision a JOIN app.question q
          ON (q.release_id,q.id)=(a.release_id,a.question_id)
        WHERE a.session_id=%s ORDER BY a.question_id,a.revision DESC
    """, (sid,)).fetchall()


def _facts(cur, s, answers):
    changes = [Fact(a["context_code"], a["revision"], a["answer"], a["is_new_event"])
               for a in answers]
    # Changes of slot value can remove one canonical event and assert another.
    # Old codes are only used for their tombstones, never as positive evidence.
    events = cur.execute("""
        SELECT e.revision,e.topic,e.code,m.context_code,m.answer,m.separate_event,
               old.context_code AS previous,q.weight
        FROM app.context_event e
        LEFT JOIN app.context_event p ON p.event_id=e.previous_id
        LEFT JOIN app.context_mapping old
          ON (old.release_id,old.topic,old.object_key,old.slot,old.code)=
             (p.release_id,p.topic,p.object_key,p.slot,p.code)
        LEFT JOIN app.context_mapping m
          ON (m.release_id,m.topic,m.object_key,m.slot,m.code)=
             (e.release_id,e.topic,e.object_key,e.slot,e.code)
        LEFT JOIN app.question q ON (q.release_id,q.context_code)=(m.release_id,m.context_code)
        WHERE e.session_id=%s ORDER BY e.revision
    """, (s["id"],)).fetchall()
    for event in events:
        code, rev = event["context_code"], event["revision"]
        if event["previous"] and event["previous"] != code:
            changes.append(Fact(event["previous"], rev, None, False))
        if code:
            separate = event["separate_event"] and event["weight"] == WEIGHTS[code]
            changes.append(Fact(code, rev, event["answer"], separate))
    # P0 validates every live head against the pinned source, including unmapped facts.
    s["live_heads"] = context.apply(cur, "READ", s["id"], s, None)["facts"]
    return latest(changes)


def _advance(cur, s, *, skip=False):
    questions = _questions(cur, s)
    answers = _answers(cur, s["id"])
    facts = _facts(cur, s, answers)
    s["projection"] = (answers, facts)
    pending = s["pending_question_id"]
    available = [q for q in questions if q["id"] == pending or q["id"] not in s["shown"]]
    if skip:
        question, stop = None, "SKIPPED"
    else:
        try:
            with cur.connection.transaction():
                available = prioritize(cur, s, available, facts)
        except (psycopg.Error, TimeoutError, OSError, ValueError):
            # Continue with the pinned V2 order when optional hints fail.
            s["selector"] = "V2"
        question, stop = select_question(available, facts, pending, s["turn_count"], s["turn_limit"])
    if question and question["id"] != pending:
        s["turn_count"] += 1
        s["shown"].append(question["id"])
        s["pending_turn_id"] = uuid4()
    if not question:
        s["pending_turn_id"] = None
    s["pending_question_id"] = question and question["id"]
    s["state"] = "ACTIVE" if question else (
        "EARLY_STOPPED" if stop in {"SKIPPED", "EXPLAIN_ONLY", "NO_QUESTION"} else "COMPLETED"
    )
    s["stop_reason"] = stop
    cur.execute("""
        UPDATE app.verification_session SET state=%s,stop_reason=%s,turn_count=%s,shown=%s,
            pending_question_id=%s,pending_turn_id=%s,p2_shadow=%s
        WHERE id=%s AND revision=%s
    """, (s["state"], stop, s["turn_count"], s["shown"], s["pending_question_id"],
          s["pending_turn_id"], shadow(s["p1"], facts), s["id"], s["revision"]))
    if cur.rowcount != 1:
        raise Failure(409)
    cur.execute("DELETE FROM app.advice WHERE assessment_id=%s", (s["assessment_id"],))


def _view(cur, s, unavailable=None, *, remember=False):
    result = dict(session_id=s["id"], session_version=s["revision"], expires_at=s["expires_at"],
                  state=s["state"], next_question=None, pending_question_id=None, turn_id=None,
                  p2_shadow=None, remaining_turns=0)
    if unavailable:
        return dict(result, state="EXPIRED" if s["elapsed"] else "EARLY_STOPPED",
                    stop_reason=unavailable,
                    **advice.fallback(unavailable, "REVOKED" if unavailable == "SOURCE_UNAVAILABLE" else "OFF"))
    if "projection" in s:
        structured, facts = s["projection"]
    else:
        structured = _answers(cur, s["id"])
        facts = _facts(cur, s, structured)
    # A newer statement or withdrawal through P0 supersedes a structured reply.
    answers = [a for a in structured if a["context_code"] in facts
               and facts[a["context_code"]].revision == a["revision"]]
    current = guidance(s["p1"], facts, answers, s["live_heads"])
    if current:
        result["safety"] = current.pop("safety")
        result["guidance"] = current
    if guide := contextual(answers, s["live_heads"]):
        if not current or current["level"] == "MEDIUM":
            result["safety"] = guide._asdict()
    result["answers"] = [
        dict(question_id=a["question_id"], prompt=a["prompt"], turn_id=a["turn_id"], answer=a["answer"],
             origin="SELF_DECLARED", options=options(a["context_code"]),
             **({"option_code": a["option_code"]} if a["option_code"] else {})) for a in answers if a["turn_id"]
    ]
    if answers:
        result["fact"] = dict(origin="SELF_DECLARED",
                              answer=max(answers, key=lambda a: a["revision"])["answer"])
    if s["state"] == "ACTIVE":
        question = next((q for q in _questions(cur, s) if q["id"] == s["pending_question_id"]), None)
        if not question or not s["pending_turn_id"]:
            raise Failure(503)
        result.update(options=options(question["context_code"], answers), next_question=question["prompt"], why=question["why"],
                      pending_question_id=question["id"], turn_id=s["pending_turn_id"],
                      remaining_turns=s["turn_limit"] - s["turn_count"])
    else:
        result.update(stop_reason=s["stop_reason"] or "COMPLETED",
                      **advice.recommend(cur, s, facts, remember=remember))
    context.check_deadlines(cur, s)
    return result


def _record(trace, result, session):
    trace.decision(session_id=result["session_id"], revision=result["session_version"],
                   epoch=session.get("epoch"), turn_count=session["turn_count"],
                   question=result.get("pending_question_id"),
                   state=result["state"], mode=result.get("advice_mode"),
                   citations=result.get("citations", []))
    if "advice" in result:
        trace.agent("kb_lookup", result["lookup"])
        if result["citations"]:
            trace.agent("citation_checked", "OK")
        if result.get("fallback_reason") in {"STALE", "SOURCE_UNAVAILABLE"}:
            trace.agent("citation_checked", "STALE")
            trace.agent("advice_invalidated", "STALE")
        if "fallback_reason" in result:
            trace.agent("fallback", result["fallback_reason"])
        trace.agent("advice_emitted", result["advice_mode"])
    return result


def attach_session(conn, owner, assessment, result, trace=None):
    """GET and analyze replays read the same state without displaying another turn."""
    with conn.connection.driver_connection.cursor(row_factory=dict_row) as cur:
        s = _lock(cur, owner, assessment)
        if "id" not in s:
            return
        if s["state"] == "EXPIRED":
            result["verification_closed"] = True
            return
        reason = "EXPIRED" if s["elapsed"] else None
        if not reason and not _available(cur, s):
            reason = "SOURCE_UNAVAILABLE"
        try:
            result["session"] = _view(cur, s, reason)
        except HTTPException as exc:
            # An expired supplement cannot hide Gate 1 or expose a stale answer.
            if exc.status_code not in (404, 422):
                raise
            result["session"] = _view(cur, s, "SOURCE_UNAVAILABLE")
        if trace:
            trace.agent("context_resumed", "OK")
            _record(trace, result["session"], s)


def _live(cur, s):
    if s["state"] == "EXPIRED" or s["elapsed"]:
        raise Failure(410)
    if not _available(cur, s):
        raise Failure(409)


def start(database, actor, trace, body):
    with transaction(database, actor) as cur:
        s = _lock(cur, actor.id, body.assessment_id, body.resume_session_id, start=True)
        trace.link_root(s["trace_id"])
        if s["route"] == "SKIP":
            raise Failure(422)
        new = "id" not in s
        if new:
            s.update(cur.execute("""
                INSERT INTO app.verification_session(id,assessment_id,owner_id,release_id,state,expires_at)
                VALUES (%s,%s,%s,%s,'ACTIVE',clock_timestamp()+interval '24 hours')
                RETURNING id,revision,state,turn_count,shown,pending_question_id,pending_turn_id,
                          stop_reason,expires_at,false AS elapsed
            """, (uuid4(), body.assessment_id, actor.id, s["release_id"])).fetchone())
        _live(cur, s)
        receipt(cur, trace, actor.id, "verify_start", body.idempotency_key,
                body.model_dump(mode="json", exclude={"idempotency_key"}), s["id"])
        if new:
            _advance(cur, s)
            trace.agent("session_opened", s["selector"])
            if s["pending_question_id"]:
                trace.agent("question_selected", s["selector"])
            else:
                trace.agent("session_closed", "OK")
        else:
            trace.agent("context_resumed", "OK")
        return _record(trace, _view(cur, s), s)


def answer(database, actor, trace, body, gateway=None):
    with transaction(database, actor) as cur:
        s = _lock(cur, actor.id, session=body.session_id)
        trace.link_root(s["trace_id"])
        _live(cur, s)
        if s["route"] == "SKIP":
            raise Failure(422)
        payload = body.model_dump(mode="json", exclude={"idempotency_key"})
        if body.option_code is None:
            payload.pop("option_code", None)  # Preserve pre-migration replay digests.
        replay = receipt(cur, trace, actor.id, "verify_answer", body.idempotency_key, payload, s["id"])
        if replay:
            return _record(trace, _view(cur, s), s)
        if s["state"] != "ACTIVE" or body.session_version != s["revision"]:
            reason = "SESSION_CLOSED" if s["state"] != "ACTIVE" else "REVISION_CONFLICT"
            trace.agent("revision_checked", reason)
            raise Failure(409)
        question = next((q for q in _questions(cur, s) if q["id"] == body.question_id), None)
        if not question:
            raise Failure(409)
        if body.replaces_turn_id:
            answers = _answers(cur, s["id"])
            previous = next((a for a in answers if a["question_id"] == body.question_id), None)
            active = _facts(cur, s, answers).get(question["context_code"])
            if (not previous or previous["turn_id"] != body.replaces_turn_id
                    or not active or active.revision != previous["revision"]):
                raise Failure(409)
            turn = previous["turn_id"]
        else:
            if body.question_id != s["pending_question_id"] or not s["pending_turn_id"]:
                raise Failure(409)
            turn = s["pending_turn_id"]
        if not body.skip:
            validate_option(question["context_code"], body.option_code, body.answer)
            # Only a reviewed, independent question may contribute. A time limit
            # observed on the page is not a separate message from the sender.
            separate = (body.answer == "YES" and question["separate_event"]
                        and question["weight"] == WEIGHTS[question["context_code"]])
            cur.execute("""
                INSERT INTO app.answer_revision
                    (session_id,release_id,question_id,revision,answer,is_new_event,turn_id,option_code)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            """, (s["id"], s["release_id"], body.question_id, s["revision"]+1,
                  body.answer, separate, turn, body.option_code))
        cur.execute("DELETE FROM app.context_proposal WHERE session_id=%s", (s["id"],))
        cur.execute("""
            UPDATE app.verification_session SET revision=revision+1
            WHERE id=%s AND revision=%s AND state='ACTIVE' AND expires_at>clock_timestamp()
        """, (s["id"], s["revision"]))
        if cur.rowcount != 1:
            raise Failure(409)
        s["revision"] += 1
        cur.execute("""
            INSERT INTO app.context_outbox(event_id,session_id,revision,kind)
            VALUES (%s,%s,%s,'INVALIDATE')
        """, (uuid4(), s["id"], s["revision"]))
        shown = s["turn_count"]
        _advance(cur, s, skip=body.skip)
        if s["turn_count"] > shown:
            trace.agent("question_selected", s["selector"])
        result = _view(cur, s, remember=True)
        attempt = advice.reserve(cur, s, gateway)
    trace.agent("context_saved", "OK")
    if not body.skip:
        trace.agent("fact_replaced" if body.replaces_turn_id else "fact_confirmed", "OK")
    if result["state"] != "ACTIVE":
        trace.agent("session_closed", "OK")
    if attempt:
        trace.agent("llm_reserved", "RESERVED")
        result, s = _explain(database, actor, trace, attempt, gateway)
    return _record(trace, result, s)


def _preview(cur, s, body, token):
    proposal = cur.execute("""
        SELECT expires_at,slot FROM app.context_proposal WHERE session_id=%s AND proposal_id=%s
        AND base_revision=%s AND expires_at>clock_timestamp() FOR UPDATE
    """, (s["id"], token, s["revision"])).fetchone()
    if not proposal:
        raise Failure(409)
    s["proposal_expiry"] = proposal["expires_at"]
    if context.allowed(cur, s, body.topic, body.code) != proposal["slot"]:
        raise Failure(422)
    old = context.current(cur, s, s["id"], body.topic, body.object_key, proposal["slot"])
    return dict(proposal_id=token, revision=s["revision"], replaces=old and old["code"])


def erase(cur, s, reason, trace_id):
    result = context.apply(cur, "DELETE", s["id"], s, SimpleNamespace(revision=s["revision"]),
                           durable=True)
    cur.execute("""
        INSERT INTO app.audit_event(action,resource,reason,before_version,after_version,trace_id,result)
        VALUES ('PURGE_CONTEXT','verification_session',%s,%s,%s,%s,'OK')
    """, (reason, str(s["revision"]), str(result["revision"]), trace_id))
    return result


def supplement(database, actor, trace, op, session, *, assessment=None, body=None, key=None):
    started = perf_counter()
    with transaction(database, actor) as cur:
        s = _lock(cur, actor.id, assessment, session)
        trace.link_root(s["trace_id"])
        before = context.budget(cur, s["assessment_id"])
        if op == "DELETE":
            payload = {"assessment": str(s["assessment_id"]), "session": str(session)}
            if body:
                payload["revision"] = body.revision
            replay = receipt(cur, trace, actor.id, "context_delete" if body else "verify_delete",
                             key, payload, session)
            if replay:
                return dict(revision=s["revision"], replayed=True)
            if s["state"] == "EXPIRED":
                raise Failure(410)
            if body and body.revision != s["revision"]:
                trace.agent("revision_checked", "REVISION_CONFLICT")
                raise Failure(409)
            result = erase(cur, s, "OWNER_REQUEST", trace.trace_id)
        else:
            _live(cur, s)
            if op == "PROPOSE":
                if s["state"] != "ACTIVE":
                    raise Failure(409)
                token = uuid4()
                payload = body.model_dump(mode="json", exclude={"idempotency_key"})
                payload.update(assessment=str(assessment), session=str(session))
                replay = receipt(cur, trace, actor.id, "context_propose", body.idempotency_key,
                                 payload, session, proposal_id=token)
                result = (_preview(cur, s, body, replay["proposal_id"]) if replay else
                          context.apply(cur, op, session, s, body, proposal_id=token))
                if not replay:
                    # Keep monitoring independent of the owner's proposal commit.
                    try:
                        with cur.connection.transaction():
                            cur.execute("""
                                UPDATE app.context_proposal SET ops_attempt_id=%s
                                 WHERE session_id=%s AND proposal_id=%s
                            """, (trace.attempt_id, session, token))
                            tracked = cur.rowcount == 1
                    except psycopg.Error:
                        tracked = False
                    trace.agent("context_proposed", "OK" if tracked else "UNTRACKED")
            else:
                result = context.apply(cur, op, session, s, body)
                if op == "CONFIRM" and not result["replayed"]:
                    if s["state"] != "ACTIVE":
                        raise Failure(409)
                    s["revision"] = result["revision"]
                    shown = s["turn_count"]
                    _advance(cur, s)
                    if s["turn_count"] > shown:
                        trace.agent("question_selected", s["selector"])
                    if s["state"] != "ACTIVE":
                        trace.agent("session_closed", "OK")
        if op == "CONFIRM":
            if result["replayed"]:
                trace.idempotency("REPLAY")
            else:
                kind = cur.execute("""
                    SELECT op FROM app.context_event WHERE session_id=%s AND revision=%s
                """,(session,result["revision"])).fetchone()["op"]
                stage = {"RETRACT":"context_withdrawn","REPLACE":"context_replaced","SET":"context_saved"}
                trace.agent(stage[kind],"OK")
        elif op == "DELETE":
            trace.agent("context_deleted","OK")
        context.audit(cur, s["assessment_id"], op, trace.trace_id, started, before,
                      status=204 if op == "DELETE" and not body else None)
        if op != "DELETE":
            context.check_deadlines(cur, s)
        return result


def _review(cur, actor, attempt):
    s = _lock(cur, actor.id, attempt.assessment, attempt.plan.session)
    if s["state"] == "EXPIRED":
        raise Failure(410)
    reason = "EXPIRED" if s["elapsed"] else None
    if not reason and not _available(cur, s):
        reason = "SOURCE_UNAVAILABLE"
    return s, _view(cur, s, reason)


def _explain(database, actor, trace, attempt, gateway):
    def commit_sent():
        with transaction(database, actor) as cur:
            current, _ = _review(cur, actor, attempt)
            if current.get("plan") != attempt.plan or not attempt.step(cur, "SENT"):
                return False
        trace.agent("dispatch_committed", "SENT")
        return True

    started = perf_counter()
    token = delivery_observer.set(trace.delivery(attempt.assessment))
    try:
        outcome = gateway.once(attempt.plan.prompt, commit_sent)
    except (OSError, RuntimeError):
        outcome = Outcome("ERROR")
    finally:
        delivery_observer.reset(token)
    ms = round((perf_counter() - started) * 1000)
    if outcome.status == "SUCCESS":
        # SENT alone is not evidence of delivery. Only a validated reply is an ACK.
        trace.agent("llm_sent", "ACKNOWLEDGED", ms)
    with transaction(database, actor) as cur:
        try:
            current, result = _review(cur, actor, attempt)
        except Failure as exc:
            if exc.status not in (404, 410):
                raise
            # Preserve the spent ledger after deletion without recreating content.
            attempt.step(cur, "ERROR" if outcome.status == "SUCCESS" else outcome.status, outcome)
            trace.agent("llm_finished", "STALE", ms)
            result = None
        else:
            valid = current.get("plan") == attempt.plan
            status = "ERROR" if outcome.status == "SUCCESS" and not valid else outcome.status
            won = attempt.step(cur, status, outcome)
            if won and valid and status == "SUCCESS":
                try:
                    with cur.connection.transaction():
                        advice.publish(cur, current, attempt.plan, outcome)
                except (psycopg.Error, ValueError):
                    # The model responded, but a failed cache write must not
                    # roll back the spent ledger or expose uncommitted output.
                    status = "STALE"
            trace.agent("llm_finished", status if valid and won else "STALE", ms)
            if valid or result.get("fallback_reason") == "PENDING":
                result = _view(cur, current)
    if result is None:
        raise Failure(410)
    return result, current
