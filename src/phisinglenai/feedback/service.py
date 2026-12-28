"""A receipt records submission, never a ground-truth label or a review decision."""
from uuid import uuid4

from phisinglenai.api.errors import Failure
from phisinglenai.persistence.history import lock_turn
from phisinglenai.verification.transaction import receipt, transaction


def _check_target(cur, owner, aid, target, kind):
    question = target.startswith("QUESTION:")
    if kind == "IRRELEVANT_QUESTION" and not question:
        raise Failure(422)
    if kind == "UNHELPFUL" and target != "ADVICE":
        raise Failure(422)
    if (question or target == "ADVICE") and kind in {"FALSE_POSITIVE", "MISSED_SIGN"}:
        raise Failure(422)
    if target == "ASSESSMENT":
        return
    if target.startswith("E"):
        exists = cur.execute("""
            SELECT 1 FROM app.evidence WHERE assessment_id=%s AND id=%s
        """, (aid, target)).fetchone()
    else:
        row = cur.execute("""
            SELECT state,shown FROM app.verification_session
            WHERE owner_id=%s AND assessment_id=%s AND expires_at>clock_timestamp()
                AND state<>'EXPIRED' FOR SHARE
        """, (owner, aid)).fetchone()
        exists = row and (target[9:] in row["shown"] if question else row["state"] != "ACTIVE")
    if not exists:
        raise Failure(422)


def submit(database, actor, trace, body):
    aid, kind, target = body.assessment_id, body.kind, body.target
    with transaction(database, actor) as cur:
        if lock_turn(cur, actor.id, aid, trace)["elapsed"]:
            raise Failure(410)
        # The parent lock also serializes distinct keys for an identical report.
        previous = cur.execute("""
            SELECT id FROM app.feedback
            WHERE owner_id=%s AND assessment_id=%s AND target=%s AND kind=%s ORDER BY created_at LIMIT 1
        """, (actor.id, aid, target, kind)).fetchone()
        fid = previous["id"] if previous else uuid4()
        payload = body.model_dump(mode="json", exclude={"idempotency_key"})
        replay = receipt(cur, trace, actor.id, "feedback", body.idempotency_key, payload, fid)
        if not replay:
            _check_target(cur, actor.id, aid, target, kind)
            if not previous:
                cur.execute("""
                    INSERT INTO app.feedback(id,owner_id,assessment_id,target,kind)
                    VALUES (%s,%s,%s,%s,%s)
                """, (fid, actor.id, aid, target, kind))
                # Adapt only a newly accepted report, under current consent. A replay
                # must never undo the owner's later explicit presentation choice.
                if kind == "UNCLEAR":
                    cur.execute("""
                        UPDATE app.preference SET concise=true,revision=revision+1
                        WHERE principal_id=%s AND remember_presentation AND NOT concise
                    """, (actor.id,))
        return dict(feedback_id=fid, state="PENDING")
