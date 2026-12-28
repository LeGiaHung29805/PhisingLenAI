"""Structured lookup for M9. Only public option-to-item IDs can enter the bounded cache."""
from dataclasses import dataclass
from threading import Lock
from uuid import UUID

from phisinglenai.api.errors import Failure
from phisinglenai.verification.transaction import transaction


@dataclass(frozen=True)
class Selection:
    assessment: UUID
    session: UUID
    revision: int
    release: str
    epoch: int
    item_ids: tuple[str, ...]


@dataclass(frozen=True)
class Citation:
    release: str
    item_id: str
    source_hash: str
    guide: str


@dataclass(frozen=True)
class Result:
    status: str
    citations: tuple[Citation, ...] = ()


def _scope(cur, actor, assessment, session):
    if actor.role != "USER":
        raise Failure(403)
    row = cur.execute("""
        SELECT s.revision,s.release_id,s.expires_at,s.state,m.kb_hash,
               m.versions->>'questions' AS bank
        FROM app.verification_session s
        JOIN app.assessment a ON (s.assessment_id,s.owner_id)=(a.id,a.owner_id)
        JOIN app.assessment_manifest m ON m.assessment_id=a.id
        WHERE s.owner_id=%s AND s.id=%s AND a.id=%s
        FOR SHARE OF a,s
    """, (actor.id, session, assessment)).fetchone()
    if not row:
        raise Failure(404)
    if row["state"] in ("EXPIRED", "EARLY_STOPPED"):
        raise Failure(410)
    row.update(cur.execute("SELECT epoch FROM app.knowledge_control FOR SHARE").fetchone())
    live = cur.execute("""
        SELECT valid_until FROM app.live_knowledge
        WHERE id=%s AND content_hash=%s AND question_version=%s AND published_at IS NOT NULL
    """, (row["release_id"], row["kb_hash"], row["bank"])).fetchone()
    if not live:
        return None
    row["deadline"] = min(row["expires_at"], live["valid_until"])
    return row


def _valid(cur, scope):
    return cur.execute("SELECT clock_timestamp()<%s AS live", (scope["deadline"],)).fetchone()["live"]


def live_heads(cur, session, release, item_ids=None):
    """Resolve confirmed heads under the caller's owner, revision and release locks."""
    return cur.execute("""
        SELECT DISTINCT i.id,i.guide,i.source_hash,e.revision,m.context_code,m.answer
        FROM app.context_head h JOIN app.context_event e USING(event_id)
        JOIN app.context_code c ON (c.release_id,c.topic,c.code,c.slot)=
                                    (e.release_id,e.topic,e.code,e.slot)
        JOIN app.live_item i ON (i.release_id,i.id)=(c.release_id,c.item_id)
        LEFT JOIN app.context_mapping m ON (m.release_id,m.topic,m.slot,m.code,m.object_key)=
            (e.release_id,e.topic,e.slot,e.code,e.object_key)
        WHERE h.session_id=%s AND c.release_id=%s AND (%s OR i.id=ANY(%s))
        ORDER BY i.id
    """, (session, release, item_ids is None, list(item_ids or ()))).fetchall()


class KnowledgeIndex:
    """One bank per worker. Never cache a guide, session, answer or authorization decision."""

    def __init__(self, database):
        self.database = database
        self._lock = Lock()
        self._identity = None
        self._options = {}

    def _index(self, cur, scope):
        identity = (scope["epoch"], scope["release_id"], scope["kb_hash"])
        with self._lock:
            if self._identity == identity:
                return self._options
        rows = cur.execute("""
            SELECT c.topic,c.code,c.item_id FROM app.context_code c JOIN app.live_item i
              ON (i.release_id,i.id)=(c.release_id,c.item_id)
            WHERE c.release_id=%s
        """, (scope["release_id"],)).fetchall()
        options = {(r["topic"], r["code"]): r["item_id"] for r in rows}
        with self._lock:
            self._identity, self._options = identity, options
        return options

    def select(self, actor, assessment: UUID, session: UUID) -> Selection | Result:
        with transaction(self.database, actor) as cur:
            scope = _scope(cur, actor, assessment, session)
            if not scope:
                return Result("REVOKED")
            index = self._index(cur, scope)
            rows = cur.execute("""
                SELECT h.topic,e.code FROM app.context_head h JOIN app.context_event e USING(event_id)
                WHERE h.session_id=%s AND e.code IS NOT NULL
            """, (session,)).fetchall()
            if not _valid(cur, scope):
                return Result("REVOKED")
            ids = {index.get((r["topic"], r["code"])) for r in rows}
            ids.discard(None)
            if not ids:
                return Result("MISS")
            return Selection(assessment, session, scope["revision"], scope["release_id"], scope["epoch"],
                             tuple(sorted(ids)[:5]))

    def resolve(self, actor, candidate: Selection) -> Result:
        """After any wait or generation, validate again before returning usable text."""
        with transaction(self.database, actor) as cur:
            scope = _scope(cur, actor, candidate.assessment, candidate.session)
            if (not scope or candidate.epoch != scope["epoch"]
                    or candidate.release != scope["release_id"]):
                return Result("REVOKED")
            if candidate.revision != scope["revision"]:
                raise Failure(409)
            if len(candidate.item_ids) > 5:
                return Result("REVOKED")
            heads = live_heads(cur, candidate.session, candidate.release, candidate.item_ids)
            rows = list({r["id"]: r for r in heads}.values())
            if tuple(r["id"] for r in rows) != candidate.item_ids or not _valid(cur, scope):
                return Result("REVOKED")
            if not rows:
                return Result("MISS")
            return Result("MATCH", tuple(Citation(candidate.release, r["id"], r["source_hash"], r["guide"])
                                         for r in rows))
