"""One local utterance, read-only snapshot. Never render QA content or call a provider."""

from .vn_scope8 import language as vi
from .vn_scope8.evidence import SLOTS
from .vn_scope82 import Agent, domain


def propose(line, topic, facts):
    if topic not in SLOTS or not isinstance(line, str) or not 0 < len(line) <= 500:
        return None
    if any(ord(c) < 32 or c in '«»“”"<>‘’`?' for c in line) or vi.PRIVATE.search(line):
        return None
    normalized = vi.norm(line)
    detected = domain(normalized)
    if vi.hit(normalized, vi.INJECT) or (detected and detected != topic):
        return None
    # Parsing has no dependency on an index. A non-null sentinel prevents opening any review corpus.
    agent = Agent(object())
    agent.topic = topic
    slots = SLOTS[topic]
    prior = {}
    for fact in facts:
        if fact["topic"] != topic or fact["object_key"] != "A":
            continue
        slot = next((i for i, codes in enumerate(slots) if fact["code"] in codes), None)
        if slot is None or slot in prior:
            return None
        prior[slot] = fact["code"]
    agent.facts.update(prior)
    result = agent.ingest(line)
    slot = agent.last_slot
    if (
        result not in {"ANSWER", "RETRACT"}
        or slot is None
        or agent.topic != topic
        or agent.hold
        or agent.pending
        or agent.disputed
        or agent.expect is not None
        or agent.new_case
    ):
        return None
    changed = {i for i in set(prior) | set(agent.facts) if prior.get(i) != agent.facts.get(i)}
    remove = result == "RETRACT"
    code = prior.get(slot) if remove else agent.facts.get(slot)
    if changed != {slot} or code not in slots[slot] or (remove and slot in agent.facts):
        return None
    return {"topic": topic, "code": code, "retract": remove, "previous": prior.get(slot)}
