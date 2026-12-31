"""Offline fallback for an unresolved slot in an already confirmed event."""
import json
from pathlib import Path

KB=Path(__file__).resolve().parents[3]/"docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag"
groups=json.loads((KB/"dialogue-kb.json").read_text(encoding="utf8"))["groups"]
cards=json.loads((KB/"clarify-dev.json").read_text(encoding="utf8"))["groups"]


def plan(topic,confirmed,uncertain,*,same_event=False,current=False,owner_verified=False):
    """The caller must resolve actor, object and revision before selecting a slot."""
    generic=dict(keep=[],choices=[],reply="Bạn muốn làm rõ việc nào trong những việc vừa kể?")
    if (same_event is not True or current is not True or owner_verified is not True
            or type(topic) is not str or topic not in groups or type(uncertain) is not int
            or uncertain not in (0,1) or not isinstance(confirmed,(tuple,list)) or len(confirmed)>2):
        return generic
    states=groups[topic]["states"]
    if any(type(code) is not str or code not in states for code in confirmed):
        return generic
    if (len({states[code]["slot"] for code in confirmed})!=len(confirmed)
            or {"GRANTED","DOWNLOADED"}<=set(confirmed)):
        return generic
    card=cards[topic][uncertain]
    keep=[code for code in confirmed if states[code]["slot"]!=uncertain]
    prefix="Theo phần bạn đã xác nhận, " if keep else ""
    if keep:
        ack=states[keep[0]]["ack"]
        prefix+=ack[0].lower()+ack[1:]+" "
    return dict(keep=keep,choices=card["choices"].copy(),reply=prefix+card["question"])
