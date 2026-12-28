"""Gate 2 recommendations. Every response rebuilds its grounding under the session lock."""
from dataclasses import dataclass
import re
from typing import Literal
from uuid import UUID, uuid4

import psycopg
from psycopg.types.json import Jsonb

from pydantic import BaseModel, ConfigDict

from phisinglenai.observability.service import request_environment
from phisinglenai.knowledge.contracts import Identifier
from phisinglenai.knowledge.retrieval import live_heads
from phisinglenai.verification.policy import GUIDE

from .provider import Outcome, Prompt
from .selection import candidates, match, positives

_ACTIONS = {
    "CTX_R03": ("PROTECT_ACCESS", "Không cung cấp mật khẩu hay mã xác thực cho người yêu cầu."),
    "CTX_R06": ("DECLINE_INSTALL", "Đừng cài ứng dụng từ liên kết được gửi riêng."),
    "CTX_R07": ("CHECK_OFFER", "Hãy đối chiếu ưu đãi trên kênh chính thức trước khi làm theo."),
    "CTX_R01": ("PAUSE", "Hãy dành thời gian kiểm tra, dù người gửi đang thúc giục."),
    "CTX_R02": ("CHECK_SENDER", "Hãy xác minh độc lập danh tính người gửi."),
    "CTX_R04": ("CHECK_ORGANIZATION", "Hãy liên hệ tổ chức qua kênh bạn tự tìm."),
}


@dataclass(frozen=True)
class Plan:
    prompt: Prompt
    epoch: int
    model: str
    generation: int
    revision: int
    policy: str
    release: str
    session: UUID


@dataclass(frozen=True)
class Attempt:
    assessment: UUID
    owner: UUID
    plan: Plan
    ticket: UUID

    def step(self, cur, status, outcome=None):
        # Only the reservation winner holds the ephemeral ticket. Never recover
        # one from the DB, including after a lost commit acknowledgement.
        return cur.execute("""
            SELECT app.explain_step(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) AS won
        """, (self.owner, self.assessment, self.plan.session, self.plan.revision,
              self.plan.generation, self.plan.model, self.plan.epoch, self.ticket, status,
              outcome.tokens if outcome else None, outcome.cost if outcome else None)).fetchone()["won"]


def fallback(reason, lookup="OFF"):
    return dict(advice=GUIDE, citations=[], advice_mode="GENERAL", lookup=lookup,
                fallback_reason=reason)


def _source_refs(s, item, card=None):
    result = [dict(kind="ITEM", id=item, release=s["release_id"])]
    if card is not None:
        result.append(dict(kind="CARD", id=str(card), release=s["release_id"]))
    return result


def _render_citations(refs):
    return [r["id"] if r["kind"] == "EVIDENCE" else f'{r["kind"]}:{r["release"]}:{r["id"]}'
            for r in refs]


class Reference(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    kind: Literal["ITEM", "CARD", "EVIDENCE"]
    id: Identifier
    release: Identifier


def _save(cur, s, template, body, refs):
    refs = [Reference.model_validate(r).model_dump() for r in refs]
    # The row is a cache, never a new source. Do not overwrite a newer decision.
    cur.execute("""
        INSERT INTO app.advice(assessment_id,context_revision,release_id,template_id,
            body_redacted,citations,knowledge_epoch,policy)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (assessment_id) DO NOTHING
    """, (s["assessment_id"], s["revision"], s["release_id"], template, body,
          Jsonb(refs), s["epoch"], s["policy_version"]))


def _context_guides(cur, s, facts):
    # As in M8 resolution, require the confirmed head and its own live item.
    # A later structured answer or withdrawal can supersede a still-present head.
    rows = live_heads(cur, s["id"], s["release_id"])
    return {r["id"]: r["guide"] for r in rows if r["answer"] == "YES" and r["context_code"] in facts
            and facts[r["context_code"]].revision == r["revision"]
            and facts[r["context_code"]].answer == "YES"}


def make_prompt(known, evidence):
    action = next((v[0] for k, v in _ACTIONS.items() if k in known), None)
    if not action or not evidence:
        return None
    return Prompt(action, tuple(sorted(known)), tuple(evidence[:5]))


def explanation(prompt, style):
    # A provider chooses presentation only. All claims and references come from
    # a fixed server vocabulary plus the freshly verified assessment.
    action = next(v[1] for v in _ACTIONS.values() if v[0] == prompt.action)
    if style == "BRIEF":
        return "Theo thông tin bạn xác nhận, " + action[0].lower() + action[1:]
    if style == "STEPS":
        return (f"1. {action} 2. Đối chiếu dấu hiệu {', '.join(prompt.evidence)} "
                "trong kết quả ban đầu. 3. Kiểm tra qua kênh chính thức do bạn tự tìm.")
    raise ValueError("Invalid presentation")


def _explain_refs(s, prompt):
    return [dict(kind="EVIDENCE", id=eid, release=s["release_id"]) for eid in prompt.evidence]


def publish(cur, s, plan, outcome: Outcome):
    _save(cur, s, "EXPLAIN_" + outcome.style, explanation(plan.prompt, outcome.style),
          _explain_refs(s, plan.prompt))


def _unmatched(cur, s, known, lookup):
    if not s.get("explain_enabled", True) or not s["explain_model"] or not cur.execute("""
        SELECT 1 FROM app.preference WHERE principal_id=%s AND allow_explain
            AND explain_generation=%s FOR SHARE
    """, (s["owner_id"], s["explain_generation"])).fetchone():
        return fallback("LOCAL_ONLY", lookup)
    evidence = cur.execute("""
        SELECT e.id FROM app.evidence e JOIN app.snapshot p ON p.id=e.snapshot_id
        WHERE e.assessment_id=%s AND e.snapshot_id=%s AND p.owner_id=%s
          AND e.source_hash=CASE WHEN e.source='HTML' THEN p.html_hash ELSE p.input_hash END
          AND e.source IN ('URL','HTML') ORDER BY e.id LIMIT 5
    """, (s["assessment_id"], s["snapshot_id"], s["owner_id"])).fetchall()
    ids = [r["id"] for r in evidence if re.fullmatch(r"E[0-9]{2,3}", r["id"])]
    prompt = make_prompt(known, ids)
    if not prompt:
        return fallback("INSUFFICIENT", lookup)
    item = cur.execute("""
        SELECT l.status,a.template_id,a.body_redacted,a.citations FROM app.llm_reservation l
        LEFT JOIN app.advice a ON a.assessment_id=l.assessment_id AND a.release_id=%s
            AND a.context_revision=%s AND a.policy=%s AND a.knowledge_epoch=%s
        WHERE l.assessment_id=%s
    """, (s["release_id"], s["revision"], s["policy_version"], s["epoch"], s["assessment_id"])).fetchone()
    refs = _explain_refs(s, prompt)
    if item and item["status"] == "SUCCESS":
        if item["template_id"] not in {"EXPLAIN_BRIEF", "EXPLAIN_STEPS"}:
            return fallback("STALE", lookup)
        style = item["template_id"].removeprefix("EXPLAIN_")
        if (item["citations"] == refs
                and item["body_redacted"] == explanation(prompt, style)):
            return dict(advice=item["body_redacted"], citations=_render_citations(refs),
                        advice_mode="EXPLAIN", lookup=lookup)
        return fallback("STALE", lookup)
    if item and item["status"] not in {"RESERVED", "SENT"}:
        return fallback(item["status"], lookup)
    s["plan"] = Plan(prompt, s["epoch"], s["explain_model"], s["explain_generation"],
                     s["revision"], s["policy_version"], s["release_id"], s["id"])
    return fallback("PENDING" if item else "NO_TEMPLATE", lookup)


def _recommend(cur, s, facts, remember):
    if s["state"] != "COMPLETED" or s["route"] != "VERIFY":
        return fallback("STOPPED")
    if not s["managed"]:
        return fallback("NO_PACKAGE")
    known = positives(facts)
    if not known or any(f.answer == "UNKNOWN" for f in facts.values()):
        return fallback("INSUFFICIENT", "MISS")
    cards = candidates(cur, s, known)
    card = match(cards, known)
    if card:
        refs = _source_refs(s, card.item, card.id)
        body = card.guide
        s["item_expiry"] = min(card.expires, s.get("item_expiry", s["release_expiry"]))
    else:
        guides = _context_guides(cur, s, facts)
        if not guides:
            return _unmatched(cur, s, known, "HINT" if cards else "MISS")
        body = " ".join(list(guides.values())[:5])
        refs = [_source_refs(s, item)[0] for item in list(guides)[:5]]
    if remember:
        _save(cur, s, "CARD" if card else "CONTEXT", body, refs)
    return dict(advice=body, citations=_render_citations(refs), advice_mode="TEMPLATE", lookup="MATCH")


def recommend(cur, s, facts, *, remember=False):
    # Isolate a retrieval or cache failure from the confirmed answer transaction.
    s.pop("plan", None)
    try:
        with cur.connection.transaction():
            env = request_environment.get()
            if env:
                # A control change cannot race the final review/commit of dispatch.
                cur.execute("SELECT pg_advisory_xact_lock_shared(hashtextextended(%s,11026))", (env,))
                controls = cur.execute("""
                    SELECT rag_enabled,explain_enabled FROM app.ops_control WHERE env=%s
                """, (env,)).fetchone()
                if controls and not controls["rag_enabled"]:
                    return fallback("LOCAL_ONLY", "OFF")
                s["explain_enabled"] = not controls or controls["explain_enabled"]
            return _recommend(cur, s, facts, remember)
    except (psycopg.Error, ValueError, TimeoutError, OSError):
        s.pop("plan", None)
        return fallback("LOOKUP_ERROR", "ERROR")


def reserve(cur, s, gateway):
    plan = s.get("plan")
    if gateway is None or not plan or gateway.model != plan.model:
        return None
    attempt = Attempt(s["assessment_id"], s["owner_id"], plan, uuid4())
    try:
        with cur.connection.transaction():
            return attempt if attempt.step(cur, "RESERVED") else None
    except psycopg.Error:
        return None
