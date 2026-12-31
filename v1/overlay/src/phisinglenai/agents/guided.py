"""Resolve the next optional context slot on the server. No text or inferred risk events."""

import json
from pathlib import Path

from .vn_scope8.evidence import GUIDES, SLOTS, digest

DECISIONS_SHA = "5e17ca5dd3b803006733aeb95268a58bc297704aee4796225535e08b776699a1"
SOURCE = "a137f3153d761defea04d6c2a20dcfc50ef62e16910721e37d3d620c219d3947"
RELEASE = "v1-local-" + SOURCE[:16]
raw = Path(__file__).with_name("v1_decisions.json").read_text(encoding="utf8")
if digest(raw) != DECISIONS_SHA:
    raise ValueError("V1 guidance drift")
BOOK = json.loads(raw)


def guide(topic, code):
    entry = GUIDES[topic]["states"][code]
    adaptation = BOOK["adaptations"].get(code)
    if not adaptation:
        return entry["ack"] + " " + entry["action"]
    return " ".join([adaptation["ack"], *[part[0] for part in adaptation["steps"].values()]])


def select(rows):
    # A withdrawal is a tombstone. Never turn it into a repeated question.
    if not rows or any(row["object_key"] != "A" for row in rows):
        return None
    current = [row for row in rows if row["code"] is not None]
    if not current:
        return {
            "question": "v1-withdrawn",
            "topic": None,
            "confirmed": [],
            "options": [],
            "prompt": "Đã rút dữ kiện",
            "why": "Bạn có thể bổ sung ý khác hoặc kết thúc với hướng dẫn chung.",
        }
    if len({r["topic"] for r in current}) != 1:
        return None
    topic = current[0]["topic"]
    if topic not in SLOTS:
        return None
    seen = set()
    confirmed = []
    for row in rows:
        if row["topic"] != topic:
            continue
        slot = row["slot"]
        if slot not in (0, 1) or slot in seen:
            return None
        seen.add(slot)
        code = row["code"]
        if code is not None:
            if (
                code not in SLOTS[topic][slot]
                or row["id"] != f"context-{topic}-{code}"
                or row["source_hash"] != SOURCE
                or row["guide"] != guide(topic, code)
                or not row["independent"]
            ):
                return None
            confirmed.append(code)
    missing = next((i for i in (0, 1) if i not in seen), None)
    if missing is None:
        prompt, why = "Đã có hướng dẫn cho thông tin bạn xác nhận", "Bạn có thể sửa, rút ý hoặc kết thúc."
        options = []
    else:
        prompt, why = BOOK["questions"][topic][missing]
        options = list(SLOTS[topic][missing])
    return {
        "topic": topic,
        "confirmed": confirmed,
        "options": options,
        "question": "v1-" + topic + "-" + (str(missing) if missing is not None else "done"),
        "prompt": prompt,
        "why": why,
    }


def plan(cur, s, facts):
    if not s.get("managed") or s["release_id"] != RELEASE or s["revision"] == 0:
        return None
    # Risk facts are never overwritten by a slot or by a negative inference.
    if any(f.answer != "NO" for f in facts.values()):
        return None
    rows = cur.execute(
        """
        SELECT h.topic,e.object_key,e.slot,e.code,i.id,i.guide,i.source_hash,i.valid_until,
               NOT EXISTS (SELECT FROM app.context_mapping m WHERE
               (m.release_id,m.topic,m.slot,m.code)=(e.release_id,e.topic,e.slot,e.code)) AS independent
          FROM app.context_head h JOIN app.context_event e USING(event_id)
          LEFT JOIN app.context_code c ON (c.release_id,c.topic,c.code,c.slot)=
              (e.release_id,e.topic,e.code,e.slot)
          LEFT JOIN app.live_item i ON (i.release_id,i.id)=(c.release_id,c.item_id)
         WHERE h.session_id=%s AND e.release_id=%s ORDER BY e.slot
    """,
        (s["id"], s["release_id"]),
    ).fetchall()
    result = select(rows)
    if result and result["confirmed"]:
        s["item_expiry"] = min(
            s.get("item_expiry", s["release_expiry"]), *(r["valid_until"] for r in rows if r["code"])
        )
    return result


def project(cur, s, facts, result):
    from . import advice

    choice = plan(cur, s, facts)
    if choice:
        # Reuse M9's own control/epoch and live-item gates for a read-only preview.
        preview = advice.recommend(cur, {**s, "state": "COMPLETED"}, facts)
        if preview["advice_mode"] == "TEMPLATE":
            choice.update(text=preview["advice"], refs=preview["citations"])
        result.pop("options", None)  # This slot has its own context codes.
        result.update(
            context_plan=choice,
            pending_question_id=choice["question"],
            next_question=choice["prompt"],
            why=choice["why"],
            remaining_turns=0,
        )
    return choice
