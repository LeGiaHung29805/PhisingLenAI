"""Read-only, scoped ranking. A hint can order questions but never answer one."""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import json
from typing import Iterable

from phisinglenai.verification.policy import WEIGHTS


@dataclass(frozen=True)
class Card:
    id: int
    codes: tuple[str, ...]
    item: str
    guide: str
    expires: object


def signature(scope, codes, release, item):
    data = json.dumps([scope, sorted(set(codes)), release, item], separators=(",", ":"), ensure_ascii=False)
    return sha256(data.encode()).hexdigest()


def positives(facts):
    return frozenset(k for k, fact in facts.items() if fact.answer == "YES")


def ranked(cards: Iterable[Card], known):
    def key(card):
        codes = set(card.codes)
        return len(known & codes) / len(known | codes), card.id

    return sorted(cards, key=key, reverse=True)[:5]


def match(cards, known):
    return next((c for c in cards if known and set(c.codes) == known), None)


def order(questions, cards, signals=()):
    # Stable ties retain priority and code from the reviewed question bank.
    freq = Counter(code for card in cards for code in card.codes)
    return sorted(questions, key=lambda q: (q["context_code"] not in signals, -freq[q["context_code"]]))


def card_scope(cur, s):
    labels = cur.execute("""
        SELECT DISTINCT l.label FROM app.predicted_label l
        JOIN app.label_evidence e USING(assessment_id,label)
        WHERE l.assessment_id=%s AND l.value='YES' ORDER BY l.label
    """, (s["assessment_id"],)).fetchall()
    return ".".join(r["label"] for r in labels)


def candidates(cur, s, known):
    scope = card_scope(cur, s)
    if not scope:
        return []
    rows = cur.execute("""
        SELECT c.id,c.positive_codes,c.signature,c.guide_id,i.guide,
               least(c.expires_at,i.valid_until) AS expires
        FROM app.context_card c JOIN app.live_item i
          ON (i.release_id,i.id)=(c.guide_release,c.guide_id)
        WHERE c.guide_release=%s AND c.scope=%s AND c.state='PUBLISHED'
          AND c.support_count>=5 AND c.reviewer_id IS NOT NULL AND c.author_id<>c.reviewer_id
          AND c.expires_at>clock_timestamp() AND cardinality(c.positive_codes) BETWEEN 1 AND 7
          AND NOT EXISTS (SELECT 1 FROM unnest(c.positive_codes) code
             WHERE NOT EXISTS (SELECT FROM app.question q
                WHERE q.release_id=c.guide_release AND q.context_code=code))
    """, (s["release_id"], scope)).fetchall()
    cards = []
    for r in rows:
        codes = r["positive_codes"]
        if (set(codes) <= WEIGHTS.keys() and codes == sorted(set(codes))
                and signature(scope, codes, s["release_id"], r["guide_id"]) == r["signature"]):
            cards.append(Card(r["id"], tuple(codes), r["guide_id"], r["guide"], r["expires"]))
    return ranked(cards, known)


def prioritize(cur, s, questions, facts):
    if s["selector"] != "V3" or not s["managed"] or s["route"] != "VERIFY":
        return questions
    cards = candidates(cur, s, positives(facts))
    # Only known feature names from Gate 1. No user text enters the selector.
    flags = cur.execute("""
        SELECT split_part(excerpt_redacted,' = ',1) AS feature FROM app.evidence
        WHERE assessment_id=%s AND snapshot_id=%s AND excerpt_redacted ~ ' = [1-9][0-9]*$'
    """, (s["assessment_id"], s["snapshot_id"])).fetchall()
    signals = {"CTX_R03"} if any(r["feature"] in {"password_input_count", "otp_pin_input_count"}
                                 for r in flags) else set()
    return order(questions, cards, signals)
