"""Source allowlist and KB administration. All changes use one DB transaction and audit."""

import psycopg
from psycopg.types.json import Jsonb

from phisinglenai.api.errors import Failure
from phisinglenai.verification.transaction import transaction

_ERRORS = {
    "P0403": 403,
    "P0404": 404,
    "P0409": 409,
    "P0422": 422,
    "23505": 409,
    "23503": 409,
    "23514": 422,
}


def change(db, actor, trace, action, body, *, source_id=None):
    payload = body.model_dump(mode="json")
    if source_id is not None:
        payload["id"] = str(source_id)
    with transaction(db, actor) as cur:
        from phisinglenai.observability.service import request_environment

        cur.execute(
            "SELECT set_config('pla.environment',%s,true),set_config('pla.actor_role',%s,true)",
            (request_environment.get(), actor.role),
        )
        try:
            result = cur.execute(
                "SELECT app.manage_knowledge(%s,%s,%s,%s) AS result",
                (actor.id, action, trace.trace_id, Jsonb(payload)),
            ).fetchone()["result"]
            # M8 returns a stored reply under the publication lock on an idempotent
            # replay. Only the original change writes a COMMITTED audit record.
            cur.execute(
                """
                INSERT INTO app.audit_event(actor_id,action,resource,reason,result,trace_id)
                SELECT %s,'KNOWLEDGE_REPLAY',%s,'IDEMPOTENT','REPLAY',%s
                 WHERE NOT EXISTS (SELECT FROM app.audit_projection WHERE trace_id=%s)
            """,
                (actor.id, action, trace.trace_id, trace.trace_id),
            )
            return result
        except psycopg.Error as exc:
            if exc.sqlstate in _ERRORS:
                raise Failure(_ERRORS[exc.sqlstate]) from None
            if isinstance(exc, psycopg.DataError):
                raise Failure(422) from None
            raise


def _page(rows, limit):
    return {
        "items": rows[:limit],
        "next_cursor": str(rows[limit - 1]["id"]) if len(rows) > limit else None,
    }


def sources(db, actor, cursor, limit):
    with transaction(db, actor) as cur:
        rows = cur.execute(
            """
            SELECT id,uri,license,content_hash,expires_at,revision,state FROM app.source
             WHERE id>%s AND expires_at IS NOT NULL AND content_hash IS NOT NULL
             ORDER BY id LIMIT %s
        """,
            (cursor, limit + 1),
        ).fetchall()
        return _page(rows, limit)


def releases(db, actor, cursor, limit, candidate=None):
    with transaction(db, actor) as cur:
        cur.execute("SELECT epoch FROM app.knowledge_control FOR SHARE")
        pointer = cur.execute(
            "SELECT version AS current_version,epoch FROM app.knowledge_pointer"
        ).fetchone()
        rows = cur.execute(
            """
            SELECT r.id,r.question_version,r.content_hash AS hash,r.state,r.valid_until,d.decision,
                   d.published_at,CASE WHEN %s THEN d.body END AS diff
            FROM app.knowledge_release r LEFT JOIN app.knowledge_document d ON d.release_id=r.id
            WHERE r.id>%s AND (%s::text IS NULL OR r.id=%s)
            ORDER BY r.id LIMIT %s
        """,
            (candidate is not None, cursor, candidate, candidate, limit + 1),
        ).fetchall()
        if candidate and not rows:
            raise Failure(404)
        return _page(rows, limit) | pointer


def current(db, actor):
    with transaction(db, actor) as cur:
        cur.execute("SELECT epoch FROM app.knowledge_control FOR SHARE")
        row = cur.execute("""
            SELECT r.id AS release,r.question_version,r.published_at,NULL AS notice
            FROM app.live_knowledge r JOIN app.deployment d ON d.release_id=r.id
            WHERE d.scope='KNOWLEDGE' AND r.published_at IS NOT NULL
        """).fetchone()
        if not row:
            raise Failure(503)
        return row
