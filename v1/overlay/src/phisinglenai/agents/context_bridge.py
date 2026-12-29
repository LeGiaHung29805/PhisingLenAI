"""Local VN8.2 assistant for the existing authenticated context API.

One instance per owner/assessment/session/object. The caller owns credentials.
No model key, free text, reply, unreviewed citation or P1 value on the wire.
"""

from dataclasses import dataclass
from uuid import UUID, uuid4

from .vn_scope8.evidence import SLOTS
from .vn_scope82 import Agent


@dataclass(frozen=True)
class Preview:
    proposal_id: str
    request_id: str
    revision: int
    topic: str
    code: str
    previous: str | None
    retract: bool


class Conversation:
    def __init__(self, client, assessment, session, index, *, object_key="A"):
        if object_key not in ("A", "B", "C"):
            raise ValueError("object")
        self.client = client
        self.path = (
            f"/api/v1/phishing/assessments/{UUID(str(assessment))}/sessions/{UUID(str(session))}/context"
        )
        self.agent = Agent(index)
        self.obj = object_key
        self.preview = None
        self.receipt = None

    def _read(self):
        return self.client.get(self.path).raise_for_status().json()

    def consider(self, line):
        """Propose at most one difference from the server snapshot. Never confirm here."""
        self.preview = None
        self.receipt = None
        state = self._read()
        action = self.agent.ingest(line)
        draft = self.agent.respond()
        topic = self.agent.topic
        if action not in ("ANSWER", "RETRACT") or draft["mode"] not in ("ANSWER", "RETRACT"):
            return None
        slot = self.agent.last_slot
        if slot is None:
            return None
        old = next(
            (
                r["code"]
                for r in state["facts"]
                if r["topic"] == topic and r["object_key"] == self.obj and r["code"] in SLOTS[topic][slot]
            ),
            None,
        )
        drop = action == "RETRACT"
        code = old if drop else self.agent.facts.get(slot)
        if not code or (not drop and (code == old or code not in draft["facts"])):
            return None
        body = {
            "topic": topic,
            "object_key": self.obj,
            "revision": state["revision"],
            "idempotency_key": str(uuid4()),
            "code": code,
            "retract": drop,
        }
        result = self.client.post(self.path + "/proposals", json=body).raise_for_status().json()
        if result["revision"] != state["revision"] or result["replaces"] != old:
            raise ValueError("preview mismatch")
        self.preview = Preview(
            result["proposal_id"], str(uuid4()), result["revision"], topic, code, old, drop
        )
        return self.preview

    def confirm(self, preview, *, approved):
        """Pass the exact displayed preview and an explicit affirmative user action."""
        if approved is not True or not isinstance(preview, Preview) or self.preview != preview:
            raise ValueError("approval required for current proposal")
        if self.receipt is None:
            body = {k: getattr(preview, k) for k in ("revision", "proposal_id", "request_id")}
            self.receipt = self.client.post(self.path + "/confirm", json=body).raise_for_status().json()
        return self._read()
